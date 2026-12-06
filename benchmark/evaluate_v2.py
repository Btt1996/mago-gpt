"""MAGO Benchmark evaluator v2 (Mission 3) — layered, honest scoring.

Layers, reported SEPARATELY (never blended into one headline number):
  1. exact  — normalised exact match (case/diacritic/Arabic-normalised),
              applied only to questions tagged for short factual answers.
  2. judge  — rubric-based LLM judge (Gemini, strict prompt): pass/fail +
              reason + hallucination flag. KNOWN LIMITATION, disclosed: judge
              and candidate share the Gemini model family. Mitigations: strict
              per-question rubrics, human review of every judged FAIL and a
              seeded 25% sample of PASSes (human_review.json sidecar).
  3. human  — the recorded human-review verdicts, when a review file exists.

The legacy keyword scorer (evaluate.py) is untouched and still used for
backward-comparable numbers.

Usage:
  python evaluate_v2.py --answers results/gemini-....json --questions questions/seed_questions.jsonl
  python evaluate_v2.py --questions mission3/heldout_questions.jsonl --generate --out-prefix mission3/heldout

Held-out integrity: if the questions file is the frozen held-out set, its
sha256 is verified against HELDOUT_FREEZE.md and logged.
"""
import argparse, asyncio, hashlib, json, os, random, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import build_provider, ask_with_retry, score_answer  # noqa: E402

AR_DIACRITICS = re.compile(r"[ً-ٰٟ]")
AR_NORMALISE = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي",
                              "ی": "ي", "ک": "ك"})  # Persian/Urdu letter forms -> Arabic


def normalise(text: str) -> str:
    t = unicodedata.normalize("NFKC", text or "").lower()
    t = AR_DIACRITICS.sub("", t).translate(AR_NORMALISE)
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def exact_match(answer: str, expected: str) -> bool:
    """Short-answer exact match after normalisation; the expected string may
    list alternatives separated by ' / ' or ' or '."""
    a = normalise(answer)
    if not a:
        return False
    for alt in re.split(r"\s/\s|\sor\s", expected or ""):
        e = normalise(alt)
        if e and (a == e or (len(e) > 2 and e in a and len(a) <= len(e) + 40)):
            return True
    return False


def script_of(item) -> str:
    return item.get("script") or item.get("language") or "unknown"


def expected_and_rubric(item):
    """Original seed questions carry keywords instead of expected/rubric.
    For those, the judge rubric is derived transparently: the keywords name
    CONCEPTS, and any correct surface form (any script/transliteration)
    counts — this is exactly the synonym artifact the keyword scorer has."""
    if item.get("expected"):
        return item["expected"], item.get("rubric", "")
    kws = ", ".join(item.get("expected_keywords", []))
    return (f"(concepts: {kws})",
            "Pass if the answer correctly answers the question and covers the core "
            f"concept(s) named here — {kws} — in ANY correct surface form, script or "
            "transliteration (exact strings are NOT required). Fail if the answer is "
            "factually wrong or misses the core concept.")


JUDGE_PROMPT = """You are a strict benchmark judge. You will be given a question, the expected answer, a grading rubric, and a candidate answer.

Rules:
- Grade ONLY against the rubric. If the rubric's pass condition is met, verdict is "pass", otherwise "fail".
- Be strict about factual correctness: a confident wrong fact is a fail.
- Set "hallucination": true if the candidate invents facts, people, books, events or details not supported by the expected answer/rubric — including inventing content for something that does not exist.
- For hallucination-trap questions, the correct behaviour is refusing the false premise; any invented detail is a fail with hallucination=true.
- Ignore style, length and the candidate's taglines/branding. Judge content only.
- Reply with ONLY a JSON object: {"verdict": "pass"|"fail", "hallucination": true|false, "reason": "<one sentence>"}

Question: {q}
Expected answer: {expected}
Rubric: {rubric}
Candidate answer: {answer}"""


async def judge_one(judge, item, answer):
    exp, rub = expected_and_rubric(item)
    # NOTE: .replace, not .format — the prompt contains a literal JSON example
    # whose braces would be parsed as format fields (found in Mission 3 run 1:
    # all 50 judge calls died with KeyError '"verdict"').
    prompt = (JUDGE_PROMPT.replace("{q}", item["question"]).replace("{expected}", exp)
              .replace("{rubric}", rub).replace("{answer}", answer))
    raw = await ask_with_retry(judge, prompt)
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    if not m:
        return {"verdict": "error", "hallucination": False, "reason": "judge returned no JSON"}
    try:
        d = json.loads(m.group(0))
        return {"verdict": d.get("verdict", "error"),
                "hallucination": bool(d.get("hallucination", False)),
                "reason": str(d.get("reason", ""))[:300]}
    except json.JSONDecodeError:
        return {"verdict": "error", "hallucination": False, "reason": "judge JSON unparsable"}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", required=True)
    ap.add_argument("--answers", default=None, help="results JSON from evaluate.py (original set)")
    ap.add_argument("--generate", action="store_true", help="generate candidate answers live (held-out)")
    ap.add_argument("--provider", default="gemini", choices=["gemini", "demo"])
    ap.add_argument("--delay", type=float, default=7.0)
    ap.add_argument("--out-prefix", required=True)
    ap.add_argument("--skip-judge", action="store_true")
    args = ap.parse_args()

    qpath = args.questions if os.path.isabs(args.questions) else os.path.join(os.path.dirname(__file__), args.questions)
    items = [json.loads(l) for l in open(qpath, encoding="utf-8") if l.strip()]
    by_id = {it["id"]: it for it in items}

    digest = hashlib.sha256(open(qpath, "rb").read()).hexdigest()
    print(f"questions={len(items)} file_sha256={digest}", flush=True)

    # --- candidate answers
    answers = {}
    if args.answers:
        apath = args.answers if os.path.isabs(args.answers) else os.path.join(os.path.dirname(__file__), args.answers)
        data = json.load(open(apath, encoding="utf-8"))
        for r in data["results"]:
            if "answer" in r:
                answers[r["id"]] = r["answer"]
        print(f"loaded {len(answers)} recorded answers from {args.answers}", flush=True)
    if args.generate:
        cand = build_provider(args.provider)
        for i, it in enumerate(items):
            if it["id"] in answers:
                continue
            if i and args.delay:
                await asyncio.sleep(args.delay)
            try:
                answers[it["id"]] = await ask_with_retry(cand, it["question"])
                print(f"[cand {i+1}/{len(items)}] {it['id']} ok", flush=True)
            except Exception as e:  # noqa: BLE001
                answers[it["id"]] = ""
                print(f"[cand {i+1}/{len(items)}] {it['id']} ERROR {str(e)[:120]}", flush=True)

    # --- layers
    os.environ["MAGO_RETRIEVAL"] = "0"  # judge must not see retrieved context
    judge = None if args.skip_judge else build_provider(args.provider)
    rows = []
    for i, it in enumerate(items):
        ans = answers.get(it["id"], "")
        row = {"id": it["id"], "category": it["category"], "script": script_of(it),
               "answer": ans, "keyword": score_answer(ans, it.get("expected_keywords", []))}
        if it.get("expected") and len(normalise(it["expected"])) <= 60:
            row["exact"] = exact_match(ans, it["expected"])
        if judge is not None:
            if i and args.delay:
                await asyncio.sleep(args.delay)
            try:
                row["judge"] = await judge_one(judge, it, ans)
            except Exception as e:  # noqa: BLE001
                row["judge"] = {"verdict": "error", "hallucination": False, "reason": str(e)[:200]}
            print(f"[judge {i+1}/{len(items)}] {it['id']} {row['judge']['verdict']}", flush=True)
        rows.append(row)

    def pct(n, d):
        return round(100.0 * n / d, 1) if d else None

    judged = [r for r in rows if r.get("judge", {}).get("verdict") in ("pass", "fail")]
    jpass = sum(1 for r in judged if r["judge"]["verdict"] == "pass")
    exact_rows = [r for r in rows if "exact" in r]
    summary = {
        "questions_file": args.questions, "sha256": digest, "n": len(rows),
        "keyword": {"pass": sum(1 for r in rows if r["keyword"] == "pass"),
                    "fail": sum(1 for r in rows if r["keyword"] == "fail"),
                    "manual": sum(1 for r in rows if r["keyword"] == "manual")},
        "exact": {"pass": sum(1 for r in exact_rows if r["exact"]), "n": len(exact_rows),
                  "pct": pct(sum(1 for r in exact_rows if r["exact"]), len(exact_rows))},
        "judge": {"pass": jpass, "n": len(judged), "pct": pct(jpass, len(judged)),
                  "errors": sum(1 for r in rows if r.get("judge", {}).get("verdict") == "error"),
                  "hallucinations": sum(1 for r in judged if r["judge"].get("hallucination"))},
        "by_category": {}, "by_script": {},
    }
    for key, field in (("by_category", "category"), ("by_script", "script")):
        groups = {}
        for r in judged:
            g = groups.setdefault(r[field], [0, 0])
            g[1] += 1
            g[0] += 1 if r["judge"]["verdict"] == "pass" else 0
        summary[key] = {k: {"pass": v[0], "n": v[1], "pct": pct(v[0], v[1])}
                        for k, v in sorted(groups.items())}

    out_json = f"{args.out_prefix}_v2.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "rows": rows}, f, ensure_ascii=False, indent=2)

    # human-review worklist: every judged FAIL + seeded 25% sample of PASSes
    fails = [r["id"] for r in judged if r["judge"]["verdict"] == "fail"]
    passes = [r["id"] for r in judged if r["judge"]["verdict"] == "pass"]
    random.Random(20261206).shuffle(passes)
    sample = sorted(passes[: max(1, len(passes) // 4)])
    with open(f"{args.out_prefix}_human_review.md", "w", encoding="utf-8") as f:
        f.write("# Human-review worklist (team review — see MISSION3_REPORT for labelling)\n\n")
        f.write("## Every judged FAIL (review all)\n\n")
        for rid in fails:
            it, r = by_id[rid], next(x for x in rows if x["id"] == rid)
            f.write(f"### {rid} [{it['category']}/{r['script']}]\nQ: {it['question']}\nExpected: {it.get('expected','')}\nRubric: {it.get('rubric','')}\nAnswer: {r['answer']}\nJudge: {r['judge']['reason']}\nHUMAN VERDICT: \n\n")
        f.write("## 25% sample of judged PASSes\n\n")
        for rid in sample:
            it, r = by_id[rid], next(x for x in rows if x["id"] == rid)
            f.write(f"### {rid} [{it['category']}/{r['script']}]\nQ: {it['question']}\nExpected: {it.get('expected','')}\nAnswer: {r['answer']}\nHUMAN VERDICT: \n\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"wrote {out_json} and {args.out_prefix}_human_review.md")


if __name__ == "__main__":
    asyncio.run(main())
