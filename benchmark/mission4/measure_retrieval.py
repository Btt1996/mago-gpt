#!/usr/bin/env python3
"""Mission 4 Phase 2 — labelled retrieval measurement for MAGO GPT.

Loads apps/api/app/retrieval.py against ONE knowledge-base file and scores
it on the team-authored labelled set (retrieval_queries.jsonl, same dir).

Method
------
* The KB file under test is copied, alone, into a temp dir pointed to by
  MAGO_CORPUS_DIR, so measurement covers the KB only — the production
  seed_examples.jsonl overlay is NOT loaded here (documented limitation).
* k = retrieval.TOP_K (production top-k) and the threshold is the
  production one (retrieval.MIN_SCORE, overridable for tuning experiments
  via --min-score, which sets MAGO_RETRIEVAL_MIN_SCORE).
* expected_ids are *acceptable* relevant records (alternatives that cover
  the same fact count as relevant; a query does not require all of them).
  - precision@k: retrieved slots that are expected / all retrieved slots
    (relevant queries only; a query retrieving nothing contributes 0 slots)
  - recall@k (success@k): share of relevant queries with >=1 expected
    record in the top-k
  - false-injection rate: share of irrelevant queries that retrieved
    anything at all (production behaviour would inject that context)

This labelled set is the ONLY tuning signal used in Phase 2. The sealed
benchmark sets (benchmark/mission3/) were never consulted here.

Usage:
  python measure_retrieval.py --kb <knowledge_base.jsonl> \
      [--queries retrieval_queries.jsonl] [--min-score 2.0] \
      --out results.json
"""
import argparse, importlib, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "apps", "api"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kb", required=True)
    ap.add_argument("--queries", default=os.path.join(HERE, "retrieval_queries.jsonl"))
    ap.add_argument("--min-score", type=float, default=None,
                    help="override MAGO_RETRIEVAL_MIN_SCORE for this run")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="mago-meas-")
    try:
        shutil.copyfile(args.kb, os.path.join(tmp, "knowledge_base.jsonl"))
        os.environ["MAGO_CORPUS_DIR"] = tmp
        if args.min_score is not None:
            os.environ["MAGO_RETRIEVAL_MIN_SCORE"] = str(args.min_score)
        import app.retrieval as retrieval
        importlib.reload(retrieval)

        queries = [json.loads(l) for l in open(args.queries, encoding="utf-8") if l.strip()]
        k = retrieval.TOP_K
        threshold = retrieval._min_score()

        detail, rel_slots, rel_hits, rel_success, rel_n = [], 0, 0, 0, 0
        irr_injected, irr_n = 0, 0
        for q in queries:
            got = retrieval.retrieve_records(q["query"], top_k=k)
            got_ids = [g["id"] for g in got]
            hits = [i for i in got_ids if i in q["expected_ids"]]
            row = {"id": q["id"], "type": q["type"], "lang": q["lang"],
                   "query": q["query"], "expected_ids": q["expected_ids"],
                   "retrieved_ids": got_ids,
                   "scores": [g["score"] for g in got], "hits": hits}
            detail.append(row)
            if q["type"] == "relevant":
                rel_n += 1
                rel_slots += len(got_ids)
                rel_hits += len(hits)
                rel_success += 1 if hits else 0
            else:
                irr_n += 1
                irr_injected += 1 if got_ids else 0

        summary = {
            "kb_file": os.path.abspath(args.kb),
            "kb_records": sum(1 for l in open(args.kb, encoding="utf-8") if l.strip()),
            "k": k, "threshold_min_score": threshold,
            "relevant_queries": rel_n, "irrelevant_queries": irr_n,
            "precision_at_k": round(rel_hits / rel_slots, 4) if rel_slots else 0.0,
            "recall_at_k_success": round(rel_success / rel_n, 4) if rel_n else 0.0,
            "false_injection_rate": round(irr_injected / irr_n, 4) if irr_n else 0.0,
            "false_injected_queries": irr_injected,
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"summary": summary, "per_query": detail}, f,
                      ensure_ascii=False, indent=1)
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
