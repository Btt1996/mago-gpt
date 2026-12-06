"""Mission 4 Phase 2 — merged knowledge base + retrieval regression tests.

Offline: reads the repo corpus files and the team-authored labelled set
(benchmark/mission4/retrieval_queries.jsonl) and exercises
app.retrieval at the production threshold/top-k.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import retrieval

REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")
KB = os.path.join(REPO, "corpus", "knowledge_base.jsonl")
NEEDS_REVIEW = os.path.join(REPO, "corpus", "needs_review.jsonl")
LABELLED = os.path.join(REPO, "benchmark", "mission4", "retrieval_queries.jsonl")


def _jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _labelled(qid):
    return next(q for q in _jsonl(LABELLED) if q["id"] == qid)


def test_merged_kb_loads_with_unique_ids():
    recs = _jsonl(KB)
    assert len(recs) == 625
    ids = [r["id"] for r in recs]
    assert len(set(ids)) == len(ids)
    # retrieval layer loads the merged KB (plus the seed overlay, id-less)
    loaded_ids = {r["id"] for r in retrieval._records() if r["id"]}
    assert set(ids) <= loaded_ids


def test_needs_review_records_are_not_retrievable():
    kb_ids = {r["id"] for r in _jsonl(KB)}
    held_out = _jsonl(NEEDS_REVIEW)
    assert len(held_out) == 17
    assert all(r["verification_status"] == "needs-review" for r in held_out)
    held_ids = {r["id"] for r in held_out}
    assert not (held_ids & kb_ids)
    loaded_ids = {r["id"] for r in retrieval._records() if r["id"]}
    assert not (held_ids & loaded_ids)


def test_retrieval_returns_expected_records_for_labelled_queries():
    for qid in ("rq-01", "rq-24", "rq-37"):  # Chambi / millimes / lablabi
        q = _labelled(qid)
        got_ids = [r["id"] for r in retrieval.retrieve_records(q["query"])]
        assert set(got_ids) & set(q["expected_ids"]), (qid, got_ids)


def test_irrelevant_labelled_queries_inject_nothing():
    for qid in ("iq-02", "iq-03", "iq-10"):  # Python / Tokyo weather / bitcoin
        q = _labelled(qid)
        assert retrieval.retrieve(q["query"]) == [], qid
        assert retrieval.retrieval_block(
            [{"role": "user", "content": q["query"]}]) == ""
