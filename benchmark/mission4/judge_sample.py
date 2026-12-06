"""Mission 4 R1b — stratified judge sample over the expansion-350 answers.

Loads the R1a evaluate_v2 output (candidate answers + keyword/exact layers),
draws a stratified random sample (strata = category, RNG seed 42) of the
AUTO-scored items (scoring == "auto"), judges each sampled answer with
evaluate_v2.judge_one (Gemini judge, spaced calls), and — second priority —
also judges every manual-scored NON-multi-turn item (multi-turn items are
handled by multiturn_pass.py with full conversation context).

Checkpointed: verdicts are written to the output JSON after every item, and
items already present in the output are skipped on re-run (resume-safe; a
re-run never re-judges a completed item).

Usage (from benchmark/):
  python mission4/judge_sample.py [--sample-size 170] [--seed 42] [--delay 7]
Outputs: mission4/expansion350_judge_sample.json
"""
import argparse, asyncio, json, os, random, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
os.environ["MAGO_RETRIEVAL"] = "0"  # judge must not see retrieved context

from evaluate import build_provider  # noqa: E402
from evaluate_v2 import judge_one  # noqa: E402

ANSWERS = os.path.join(HERE, "expansion350_v2.json")
QUESTIONS = os.path.join(BENCH, "questions", "mission4_expansion_350.jsonl")
OUT = os.path.join(HERE, "expansion350_judge_sample.json")


def stratified_sample(items, n, seed):
    """Proportional allocation per category (largest remainder), seeded RNG."""
    rng = random.Random(seed)
    by_cat = defaultdict(list)
    for it in items:
        by_cat[it["category"]].append(it["id"])
    total = sum(len(v) for v in by_cat.values())
    alloc, remainders = {}, []
    for cat, ids in by_cat.items():
        exact = n * len(ids) / total
        alloc[cat] = int(exact)
        remainders.append((exact - int(exact), cat))
    left = n - sum(alloc.values())
    for _, cat in sorted(remainders, reverse=True)[:left]:
        alloc[cat] += 1
    sampled = []
    for cat, ids in sorted(by_cat.items()):
        pool = sorted(ids)
        rng.shuffle(pool)
        sampled.extend(pool[: alloc[cat]])
    return sorted(sampled), {c: alloc[c] for c in sorted(alloc)}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample-size", type=int, default=170)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--delay", type=float, default=7.0)
    ap.add_argument("--skip-manual-extra", action="store_true",
                    help="judge only the auto-scored sample")
    args = ap.parse_args()

    items = [json.loads(l) for l in open(QUESTIONS, encoding="utf-8") if l.strip()]
    by_id = {it["id"]: it for it in items}
    data = json.load(open(ANSWERS, encoding="utf-8"))
    rows = {r["id"]: r for r in data["rows"]}

    auto_items = [it for it in items if it.get("scoring") == "auto"]
    sample_ids, alloc = stratified_sample(auto_items, args.sample_size, args.seed)
    manual_extra_ids = []
    if not args.skip_manual_extra:
        manual_extra_ids = sorted(it["id"] for it in items
                                  if it.get("scoring") == "manual"
                                  and it.get("type") != "multi-turn")
    print(f"auto pool={len(auto_items)} sample={len(sample_ids)} alloc={alloc}", flush=True)
    print(f"manual non-multi-turn extra={len(manual_extra_ids)}", flush=True)

    out = {"seed": args.seed, "sample_size": len(sample_ids),
           "allocation_by_category": alloc,
           "sample_ids": sample_ids,
           "manual_extra_ids": manual_extra_ids,
           "results": {}}
    if os.path.exists(OUT):
        prev = json.load(open(OUT, encoding="utf-8"))
        if prev.get("sample_ids") == sample_ids:
            out["results"] = prev.get("results", {})
            print(f"resuming: {len(out['results'])} verdicts already saved", flush=True)

    judge = build_provider("gemini")
    todo = [("sample", i) for i in sample_ids] + [("manual_extra", i) for i in manual_extra_ids]
    for k, (group, rid) in enumerate(todo):
        if rid in out["results"]:
            continue
        if k and args.delay:
            await asyncio.sleep(args.delay)
        row = rows.get(rid, {})
        ans = row.get("answer", "")
        try:
            verdict = await judge_one(judge, by_id[rid], ans)
        except Exception as e:  # noqa: BLE001
            verdict = {"verdict": "error", "hallucination": False, "reason": str(e)[:200]}
        out["results"][rid] = {"group": group, "keyword": row.get("keyword"),
                               "exact": row.get("exact"), "judge": verdict}
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"[{k+1}/{len(todo)}] {rid} ({group}) {verdict['verdict']}", flush=True)

    judged = [v for v in out["results"].values() if v["judge"]["verdict"] in ("pass", "fail")]
    print(json.dumps({
        "sample": {"n_judged": sum(1 for v in judged if v["group"] == "sample"),
                   "pass": sum(1 for v in judged if v["group"] == "sample" and v["judge"]["verdict"] == "pass")},
        "manual_extra": {"n_judged": sum(1 for v in judged if v["group"] == "manual_extra"),
                         "pass": sum(1 for v in judged if v["group"] == "manual_extra" and v["judge"]["verdict"] == "pass")},
        "hallucinations": sum(1 for v in judged if v["judge"].get("hallucination")),
        "errors": sum(1 for v in out["results"].values() if v["judge"]["verdict"] == "error"),
    }, ensure_ascii=False, indent=2))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    asyncio.run(main())
