import os, json, uuid, time, threading, httpx
from collections import deque
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

def get_provider():
    if os.environ.get("GEMINI_API_KEY"):
        from .providers.gemini import GeminiProvider; return GeminiProvider()
    if os.environ.get("HUGGINGFACE_API_TOKEN"):
        from .providers.huggingface import HuggingFaceProvider; return HuggingFaceProvider()
    if os.environ.get("OPENAI_API_KEY"):
        from .providers.openai_compatible import OpenAICompatibleProvider; return OpenAICompatibleProvider()
    from .providers.demo import DemoProvider; return DemoProvider()

# AUDIT FIX (MAGO-AUD-001): CORS was allow_origins=["*"] for all methods/headers.
# Default is now the local web app only; widen explicitly via MAGO_CORS_ORIGINS
# (comma-separated) in deployment environments that need it.
_cors = [o.strip() for o in os.environ.get(
    "MAGO_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]

app = FastAPI(title="MAGO GPT API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=_cors, allow_methods=["GET", "POST", "DELETE", "OPTIONS"], allow_headers=["Content-Type"])
provider = get_provider()
conversations: dict[str, list[dict]] = {}  # in-memory; DATABASE_URL accepted for future Postgres path

MAX_HISTORY_SENT = 20  # AUDIT FIX (MAGO-AUD-006): window sent to the provider; stored history is kept whole

def _provider_window(hist: list[dict]) -> list[dict]:
    return hist[-MAX_HISTORY_SENT:]

# AUDIT FIX (MAGO-AUD-007, PARTIAL): per-client-IP rate limiting on the endpoints
# that spend the owner's provider quota (chat, streaming chat, conversation
# creation). Sliding window, stdlib only, in-memory (per-process — a multi-worker
# deployment needs a shared store; noted in AUDIT_REPORT.md). /health and
# /api/models are exempt. Authentication/user isolation remain OPEN (AUD-007).
try:
    RATE_LIMIT_PER_MIN = int(os.environ.get("MAGO_RATE_LIMIT_PER_MIN", "20"))
except ValueError:
    RATE_LIMIT_PER_MIN = 20
RATE_LIMIT_WINDOW = 60.0  # seconds
_rate_buckets: dict[str, deque] = {}
_rate_lock = threading.Lock()

def rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _rate_lock:
        q = _rate_buckets.setdefault(ip, deque())
        while q and now - q[0] >= RATE_LIMIT_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT_PER_MIN:
            retry = max(1, int(RATE_LIMIT_WINDOW - (now - q[0])) + 1)
            raise HTTPException(429, "rate limit exceeded — please retry shortly",
                                headers={"Retry-After": str(retry)})
        q.append(now)

def _resolve_conversation(body: "ChatIn") -> tuple[str, list[dict]]:
    # AUDIT FIX (MAGO-AUD-005): an explicit conversation_id must already exist —
    # unknown IDs are a 404, not a silently created empty conversation (which
    # made the model answer context-free while the client believed it had
    # memory). No id at all still creates a fresh conversation.
    if body.conversation_id is not None:
        hist = conversations.get(body.conversation_id)
        if hist is None:
            raise HTTPException(404, "conversation not found")
        return body.conversation_id, hist
    cid = str(uuid.uuid4())
    hist = conversations[cid] = []
    return cid, hist

def _provider_error(e: Exception) -> HTTPException:
    # Sanitised provider errors: never leak upstream internals to the client.
    if isinstance(e, httpx.HTTPStatusError) and e.response.status_code == 429:
        return HTTPException(429, "model provider rate limit reached — please retry shortly")
    return HTTPException(502, "model provider error — please retry")

ALLOWED_LANGUAGES = {"auto", "derja", "arabic", "french", "english"}

class ChatIn(BaseModel):
    # AUDIT FIX (MAGO-AUD-002): message was an unbounded str (empty and 200k-char
    # messages were accepted with 200). Length + language are now validated.
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str | None = Field(default=None, max_length=128)
    language: str = "auto"

    @field_validator("language")
    @classmethod
    def _lang(cls, v: str) -> str:
        if v not in ALLOWED_LANGUAGES:
            raise ValueError(f"language must be one of {sorted(ALLOWED_LANGUAGES)}")
        return v

class ConvIn(BaseModel):
    title: str = Field(default="New conversation", max_length=200)

@app.get("/health")
def health(): return {"status": "ok", "service": "mago-gpt", "provider": provider.name}

@app.get("/api/models")
def models(): return {"provider": provider.name, "models": [
    {"id": "demo", "label": "MAGO Demo (offline)"},
    {"id": os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"), "label": "Gemini 3.5 Flash-Lite via Google AI Studio free tier (needs GEMINI_API_KEY)"},
    {"id": os.environ.get("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct"), "label": "Qwen2.5-7B-Instruct via HF (needs token + paid credits — HF inference is no longer free)"}]}

@app.post("/api/conversations", dependencies=[Depends(rate_limit)])
def create_conv(body: ConvIn = ConvIn()):
    cid = str(uuid.uuid4()); conversations[cid] = []; return {"id": cid, "title": body.title}

@app.post("/api/conversations/{cid}/rewind")
def rewind_conv(cid: str):
    # Supports the web UI's Regenerate (MAGO-AUD-005): drop the last exchange
    # (trailing assistant reply + the user message that prompted it) so a
    # re-send does not duplicate the pair in the model's context.
    hist = conversations.get(cid)
    if hist is None: raise HTTPException(404, "conversation not found")
    removed = 0
    if hist and hist[-1]["role"] == "assistant": hist.pop(); removed += 1
    if hist and hist[-1]["role"] == "user": hist.pop(); removed += 1
    return {"id": cid, "removed": removed, "messages": len(hist)}

@app.get("/api/conversations")
def list_convs(): return [{"id": k, "messages": len(v)} for k, v in conversations.items()]

@app.get("/api/conversations/{cid}")
def get_conv(cid: str):
    if cid not in conversations: raise HTTPException(404, "conversation not found")
    return {"id": cid, "messages": conversations[cid]}

@app.delete("/api/conversations/{cid}")
def del_conv(cid: str):
    conversations.pop(cid, None); return {"deleted": cid}

@app.post("/api/chat", dependencies=[Depends(rate_limit)])
async def chat(body: ChatIn):
    cid, hist = _resolve_conversation(body)
    hist.append({"role": "user", "content": body.message})
    try:
        reply = await provider.chat(_provider_window(hist), body.language)
    except Exception as e:
        # AUDIT FIX (MAGO-AUD-003): a failed provider call no longer leaves an
        # orphan user message in history, and the client gets a sanitised
        # 429/502 instead of a bare 500 "Internal Server Error".
        hist.pop()
        raise _provider_error(e)
    hist.append({"role": "assistant", "content": reply})
    from .language import detect_language
    return {"conversation_id": cid, "reply": reply, "language": detect_language(body.message), "provider": provider.name}

@app.post("/api/chat/stream", dependencies=[Depends(rate_limit)])
async def chat_stream(body: ChatIn):
    cid, hist = _resolve_conversation(body)
    hist.append({"role": "user", "content": body.message})
    async def gen():
        full = ""
        try:
            async for tok in provider.stream(_provider_window(hist), body.language):
                full += tok
                yield f"data: {json.dumps({'token': tok})}\n\n"
        except Exception:
            # AUDIT FIX (MAGO-AUD-003): mid-stream failures now emit an explicit
            # error frame instead of silently truncating the stream; a partial
            # reply is never stored as if it were complete.
            if not full:
                hist.pop()
            yield f"data: {json.dumps({'error': 'model provider error — please retry'})}\n\n"
            return
        hist.append({"role": "assistant", "content": full})
        yield f"data: {json.dumps({'done': True, 'conversation_id': cid})}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")
