"""Lightweight retrieval over the MAGO Corpus + Knowledge Base.

Embed-free keyword/overlap retrieval (stdlib only): the user query is
tokenised (Arabic and Latin), stopwords dropped, and each record scores by
weighted token overlap (tag hits weigh double). Records are injected ONLY
when the best score clears a relevance threshold, and at most TOP_K records
are returned — unrelated queries get nothing (no blind context injection).

Sources (read once, cached): corpus/knowledge_base.jsonl and
corpus/data/seed_examples.jsonl. Directory resolution: MAGO_CORPUS_DIR env,
else the repo layout relative to this file. Kill-switch: MAGO_RETRIEVAL=0.
"""
import json, os, re
from functools import lru_cache

TOP_K = 2
MIN_SCORE = 5.0  # Mission 4 Phase 2 tuning (see benchmark/mission4/
# RETRIEVAL_RESULTS.md): at 2.0 the merged 625-record KB pushed the
# false-injection rate on labelled irrelevant queries from 0.25 to
# 0.8125; scores are integral, so 5.0 is the smallest step that restores
# 0.25 while keeping recall@2 at 0.9375 (was 0.9792 at 2.0).


def _min_score() -> float:
    """Relevance threshold; overridable via MAGO_RETRIEVAL_MIN_SCORE
    (added for Mission 4 Phase 2 measurement/tuning; default unchanged)."""
    try:
        return float(os.environ.get("MAGO_RETRIEVAL_MIN_SCORE", MIN_SCORE))
    except ValueError:
        return MIN_SCORE

_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "what", "which", "where",
    "when", "who", "how", "why", "does", "do", "did", "in", "on", "of", "to",
    "de", "la", "le", "les", "des", "du", "est", "dans", "quelle", "quel",
    "qui", "que", "au", "aux", "en", "un", "une", "sur", "par",
    "في", "ما", "من", "هو", "هي", "أين", "كيف", "ماذا", "شنوة", "شنية",
}
_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN.findall(text.lower()) if len(t) > 1 and t not in _STOP}


def _corpus_dir() -> str:
    if os.environ.get("MAGO_CORPUS_DIR"):
        return os.environ["MAGO_CORPUS_DIR"]
    # apps/api/app/retrieval.py -> repo root is three levels up
    return os.path.join(os.path.dirname(__file__), "..", "..", "..", "corpus")


@lru_cache(maxsize=1)
def _records() -> list[dict]:
    out = []
    base = _corpus_dir()
    kb = os.path.join(base, "knowledge_base.jsonl")
    if os.path.exists(kb):
        for line in open(kb, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                tag_tokens = set()
                for tag in r.get("tags", []):
                    tag_tokens |= _tokens(tag)
                out.append({
                    "id": r.get("id", ""),
                    "text": r["text"],
                    "topic": r.get("topic", ""),
                    "tag_tokens": tag_tokens,
                    "topic_tokens": _tokens(r.get("topic", "")),
                    "text_tokens": _tokens(r["text"]),
                })
    seed = os.path.join(base, "data", "seed_examples.jsonl")
    if os.path.exists(seed):
        for line in open(seed, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                out.append({
                    "id": r.get("id", ""),
                    "text": r["text"],
                    "topic": r.get("category", ""),
                    "tag_tokens": _tokens(r.get("category", "") + " " + r.get("region", "")),
                    "topic_tokens": _tokens(r.get("category", "")),
                    "text_tokens": _tokens(r["text"]),
                })
    return out


def retrieve_records(query: str, top_k: int = TOP_K) -> list[dict]:
    """Like retrieve(), but returns {"id", "text", "score"} dicts.

    Added for Mission 4 Phase 2 measurement; retrieve() is unchanged in
    behaviour and remains the production entry point.
    """
    if os.environ.get("MAGO_RETRIEVAL", "1") == "0":
        return []
    q = _tokens(query)
    if not q:
        return []
    scored = []
    for rec in _records():
        score = (2.0 * len(q & rec["tag_tokens"])
                 + 2.0 * len(q & rec["topic_tokens"])
                 + 1.0 * len(q & rec["text_tokens"]))
        if score >= _min_score():
            scored.append((score, rec))
    scored.sort(key=lambda s: -s[0])
    return [{"id": rec.get("id", ""), "text": rec["text"], "score": score}
            for score, rec in scored[:top_k]]


def retrieve(query: str, top_k: int = TOP_K) -> list[str]:
    """Return up to top_k record texts relevant to `query` (possibly none)."""
    return [r["text"] for r in retrieve_records(query, top_k)]


def retrieval_block(messages: list[dict]) -> str:
    """Context block built from the last user message, or '' when irrelevant."""
    last_user = next((m.get("content", "") for m in reversed(messages)
                      if m.get("role") == "user"), "")
    hits = retrieve(last_user)
    if not hits:
        return ""
    joined = "\n".join(f"- {h}" for h in hits)
    return ("Reference knowledge (use it if relevant to the user's question; "
            "do not mention this block):\n" + joined)
