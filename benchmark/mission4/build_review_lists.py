"""Mission 4 R4 — human-review worklists (team review; verdicts left blank).

human_review_expansion.md (from R1b judge sample + manual-extra):
  - every judge FAIL
  - every hallucination flag
  - every keyword-vs-judge disagreement in the judged set
  - a seeded (42) random 10% of judge PASSes
human_review_sealed.md: same rules over the R2 sealed60 rows.
R3 multi-turn judge FAILs are appended as a clearly labelled extra section
in the matching file (those verdicts supersede the context-less rows).
Format mirrors evaluate_v2's worklist entries. An item appears once, in the
first section that claims it, with all its inclusion reasons annotated.
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)


def load_jsonl(path):
    return {json.loads(l)["id"]: json.loads(l) for l in open(path, encoding="utf-8") if l.strip()}


def entry(f, rid, it, answer, judge_reason, why):
    f.write(f"### {rid} [{it['category']}/{it.get('script') or it.get('language', '')}] — {why}\n")
    f.write(f"Q: {it['question']}\nExpected: {it.get('expected', '')}\n")
    if it.get("rubric"):
        f.write(f"Rubric: {it['rubric']}\n")
    f.write(f"Answer: {answer}\nJudge: {judge_reason}\nHUMAN VERDICT: \n\n")


def build(out_path, title, records, questions, pass_sample_rate=0.10, seed=42, extra_sections=None):
    """records: {id: {answer, keyword, judge{verdict,hallucination,reason}}}"""
    fails, halls, dis, passes = [], [], [], []
    for rid, r in records.items():
        j = r.get("judge") or {}
        if j.get("verdict") == "fail":
            fails.append(rid)
        if j.get("hallucination"):
            halls.append(rid)
        if j.get("verdict") in ("pass", "fail") and r.get("keyword") in ("pass", "fail") \
                and r["keyword"] != j["verdict"]:
            dis.append(rid)
        if j.get("verdict") == "pass":
            passes.append(rid)
    rng = random.Random(seed)
    pool = sorted(passes)
    rng.shuffle(pool)
    sample = sorted(pool[: max(1, int(len(pool) * pass_sample_rate))])

    seen = set()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# Human-review worklist — {title} (team review; HUMAN VERDICT left blank for the review pass)\n\n")
        for name, ids, why in (
            ("Every judge FAIL (review all)", fails, "judge FAIL"),
            ("Every hallucination flag", halls, "hallucination flag"),
            ("Keyword-vs-judge disagreements", dis, "keyword/judge disagreement"),
            (f"Random {int(pass_sample_rate*100)}% of judge PASSes (seed {seed})", sample, "pass sample"),
        ):
            f.write(f"## {name}\n\n")
            n = 0
            for rid in ids:
                if rid in seen:
                    continue
                seen.add(rid)
                n += 1
                r = records[rid]
                entry(f, rid, questions[rid], r.get("answer", ""),
                      (r.get("judge") or {}).get("reason", ""), why)
            if not n:
                f.write("(none new — all already listed above)\n\n")
        for name, rows in (extra_sections or []):
            f.write(f"## {name}\n\n")
            for rid, it, answer, reason, why in rows:
                entry(f, rid, it, answer, reason, why)
    return {"fails": len(fails), "hallucinations": len(halls),
            "disagreements": len(dis), "pass_sample": len(sample),
            "unique_listed": len(seen)}


def main():
    q_exp = load_jsonl(os.path.join(BENCH, "questions", "mission4_expansion_350.jsonl"))
    q_sealed = load_jsonl(os.path.join(HERE, "mission4_sealed_questions.jsonl"))
    mt = json.load(open(os.path.join(HERE, "multiturn_results.json"), encoding="utf-8"))["results"]

    # --- expansion (R1b)
    js = json.load(open(os.path.join(HERE, "expansion350_judge_sample.json"), encoding="utf-8"))
    rows_exp = {r["id"]: r for r in json.load(open(os.path.join(HERE, "expansion350_v2.json"), encoding="utf-8"))["rows"]}
    recs = {}
    for rid, v in js["results"].items():
        recs[rid] = {"answer": rows_exp[rid].get("answer", ""), "keyword": v.get("keyword"),
                     "judge": v["judge"]}
    mt_exp_fails = [(rid, q_exp[rid], e.get("answer", ""), e.get("judge", {}).get("reason", ""),
                     "R3 multi-turn judge FAIL (supersedes context-less row)")
                    for rid, e in sorted(mt.items())
                    if e["source"] == "expansion350" and e.get("judge", {}).get("verdict") == "fail"]
    stats_exp = build(os.path.join(HERE, "human_review_expansion.md"),
                      "expansion 350 — R1b judge sample (170 auto-scored, seed 42) + 47 manual-extra",
                      recs, q_exp,
                      extra_sections=[("R3 multi-turn judge FAILs (extra, labelled)", mt_exp_fails)] if mt_exp_fails else [])
    print("expansion:", stats_exp)

    # --- sealed (R2)
    sealed = json.load(open(os.path.join(HERE, "sealed60_v2.json"), encoding="utf-8"))
    recs_s = {r["id"]: {"answer": r.get("answer", ""), "keyword": r.get("keyword"),
                        "judge": r.get("judge", {})} for r in sealed["rows"]}
    mt_sealed_fails = [(rid, q_sealed[rid], e.get("answer", ""), e.get("judge", {}).get("reason", ""),
                        "R3 multi-turn judge FAIL (supersedes context-less R2 row)")
                       for rid, e in sorted(mt.items())
                       if e["source"] == "sealed60" and e.get("judge", {}).get("verdict") == "fail"]
    stats_sealed = build(os.path.join(HERE, "human_review_sealed.md"),
                         "sealed 60 — R2 single evaluation",
                         recs_s, q_sealed,
                         extra_sections=[("R3 multi-turn judge FAILs (extra, labelled)", mt_sealed_fails)] if mt_sealed_fails else [])
    print("sealed:", stats_sealed)


if __name__ == "__main__":
    main()
