"""Merge the R1a shard outputs into mission4/expansion350_v2.json.

R1a ran as parallel shards of the UNMODIFIED evaluate_v2 runner (one
connector key per shard) because a single key was 429-throttled to ~1
item/3 min. This script reassembles the per-shard rows in the original
350-question order and recomputes the summary in exactly evaluate_v2's
format (judge layer empty — R1a was --skip-judge). For ids that appear in
more than one file (error-completion re-runs), the row with a non-empty
answer wins; error rows (empty answer from a failed generation) are only
kept when no successful row exists.
"""
import hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
QPATH = os.path.join(BENCH, "questions", "mission4_expansion_350.jsonl")
FILES = [os.path.join(HERE, "shards", f"expansion350_s{i}_v2.json") for i in range(1, 6)]
FILES += [os.path.join(HERE, "shards", f"expansion350_r{i}_v2.json") for i in range(5)]
FILES += [os.path.join(HERE, "shards", "expansion350_completion_v2.json")]
OUT = os.path.join(HERE, "expansion350_v2.json")

items = [json.loads(l) for l in open(QPATH, encoding="utf-8") if l.strip()]
order = [it["id"] for it in items]

best = {}
for path in FILES:
    if not os.path.exists(path):
        print(f"MISSING {path}")
        continue
    data = json.load(open(path, encoding="utf-8"))
    for row in data["rows"]:
        cur = best.get(row["id"])
        if cur is None or (not cur.get("answer") and row.get("answer")):
            best[row["id"]] = row

rows = [best[i] for i in order if i in best]
missing = [i for i in order if i not in best]
empty = [r["id"] for r in rows if not r.get("answer")]
print(f"rows={len(rows)} missing={missing} empty_answers={empty}")


def pct(n, d):
    return round(100.0 * n / d, 1) if d else None


exact_rows = [r for r in rows if "exact" in r]
summary = {
    "questions_file": "questions/mission4_expansion_350.jsonl",
    "sha256": hashlib.sha256(open(QPATH, "rb").read()).hexdigest(),
    "n": len(rows),
    "merged_from_shards": True,
    "keyword": {"pass": sum(1 for r in rows if r["keyword"] == "pass"),
                "fail": sum(1 for r in rows if r["keyword"] == "fail"),
                "manual": sum(1 for r in rows if r["keyword"] == "manual")},
    "exact": {"pass": sum(1 for r in exact_rows if r["exact"]), "n": len(exact_rows),
              "pct": pct(sum(1 for r in exact_rows if r["exact"]), len(exact_rows))},
    "judge": {"pass": 0, "n": 0, "pct": None, "errors": 0, "hallucinations": 0},
    "by_category": {}, "by_script": {},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"summary": summary, "rows": rows}, f, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
print(f"wrote {OUT}")
