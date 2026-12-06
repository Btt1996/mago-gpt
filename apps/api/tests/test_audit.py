"""Audit regression tests (2026-12-06 independent audit).

Each test names the AUDIT_REPORT.md finding it pins. These tests were written
against the PRE-fix behaviour first (they failed), then the fixes landed.
Never weaken them to get green — if one fails, the finding has regressed.
"""
import sys, os, asyncio, httpx
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient
import app.main as M
from app.main import app
from app.providers.gemini import GeminiProvider

c = TestClient(app, raise_server_exceptions=False)


# --- MAGO-AUD-002: input validation -------------------------------------------
def test_empty_message_rejected():
    assert c.post("/api/chat", json={"message": ""}).status_code == 422


def test_oversized_message_rejected():
    assert c.post("/api/chat", json={"message": "a" * 8001}).status_code == 422


def test_max_size_message_accepted():
    assert c.post("/api/chat", json={"message": "a" * 8000}).status_code == 200


def test_bogus_language_rejected():
    r = c.post("/api/chat", json={"message": "Hello", "language": "klingon"})
    assert r.status_code == 422


# --- MAGO-AUD-001: CORS is not wildcard by default -----------------------------
def test_cors_does_not_bless_arbitrary_origin():
    r = c.get("/health", headers={"Origin": "https://evil.example"})
    assert r.headers.get("access-control-allow-origin") != "*"


def test_cors_allows_local_web_app():
    r = c.get("/health", headers={"Origin": "http://localhost:3000"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"


# --- MAGO-AUD-003: provider failure handling + history integrity ----------------
class _Boom:
    name = "boom"
    async def chat(self, messages, language="auto"):
        raise RuntimeError("upstream exploded: internal-detail-must-not-leak")
    async def stream(self, messages, language="auto"):
        yield "partial-"
        raise RuntimeError("mid-stream boom")


class _RateLimited:
    name = "ratelimited"
    async def chat(self, messages, language="auto"):
        req = httpx.Request("POST", "https://example.invalid")
        resp = httpx.Response(429, request=req)
        raise httpx.HTTPStatusError("429", request=req, response=resp)
    async def stream(self, messages, language="auto"):
        raise RuntimeError("unused")


def _swap(provider):
    old = M.provider
    M.provider = provider
    return old


def test_provider_failure_is_sanitised_502_and_history_clean():
    old = _swap(_Boom())
    # AUD-005 fix changed the contract: an explicit conversation_id must exist
    # (unknown id -> 404), so seed it here. Assertions below are unchanged.
    M.conversations["audit-502"] = []
    try:
        r = c.post("/api/chat", json={"message": "hello", "conversation_id": "audit-502"})
        assert r.status_code == 502
        assert "internal-detail-must-not-leak" not in r.text
        assert M.conversations["audit-502"] == []  # no orphan user message
    finally:
        _swap(old)


def test_provider_429_maps_to_429():
    old = _swap(_RateLimited())
    M.conversations["audit-429"] = []  # seed: explicit ids must exist (AUD-005 fix)
    try:
        r = c.post("/api/chat", json={"message": "hello", "conversation_id": "audit-429"})
        assert r.status_code == 429
        assert M.conversations["audit-429"] == []
    finally:
        _swap(old)


def test_stream_failure_emits_error_frame_and_stores_nothing():
    old = _swap(_Boom())
    M.conversations["audit-stream"] = []  # seed: explicit ids must exist (AUD-005 fix)
    try:
        with c.stream("POST", "/api/chat/stream",
                      json={"message": "hi", "conversation_id": "audit-stream"}) as r:
            body = "".join(r.iter_text())
        assert '"error"' in body and '"done": true' not in body
        stored = M.conversations["audit-stream"]
        assert all(m["role"] != "assistant" for m in stored)  # partial reply not stored
    finally:
        _swap(old)


# --- MAGO-AUD-004: Gemini empty-candidates shape --------------------------------
def test_gemini_extract_text_empty_candidates():
    assert GeminiProvider._extract_text({"candidates": [], "promptFeedback": {"blockReason": "SAFETY"}}) == ""
    assert GeminiProvider._extract_text({}) == ""


# --- MAGO-AUD-006: provider history window ---------------------------------------
def test_provider_receives_windowed_history():
    seen = {}
    class _Recorder:
        name = "recorder"
        async def chat(self, messages, language="auto"):
            seen["n"] = len(messages); return "ok"
        async def stream(self, messages, language="auto"):
            yield "ok"
    old = _swap(_Recorder())
    try:
        cid = "audit-window"
        M.conversations[cid] = [{"role": "user", "content": f"m{i}"} for i in range(30)]
        r = c.post("/api/chat", json={"message": "new", "conversation_id": cid})
        assert r.status_code == 200
        assert seen["n"] == 20  # window cap, not 31
        assert len(M.conversations[cid]) == 32  # stored history kept whole
    finally:
        _swap(old)
