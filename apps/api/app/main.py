import os, json, uuid, httpx
from fastapi import FastAPI, HTTPException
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

@app.post("/api/conversations")
def create_conv(body: ConvIn = ConvIn()):
    cid = str(uuid.uuid4()); conversations[cid] = []; return {"id": cid, "title": body.title}

@app.get("/api/conversations")
def list_convs(): return [{"id": k, "messages": len(v)} for k, v in conversations.items()]

@app.get("/api/conversations/{cid}")
def get_conv(cid: str):
    if cid not in conversations: raise HTTPException(404, "conversation not found")
    return {"id": cid, "messages": conversations[cid]}

@app.delete("/api/conversations/{cid}")
def del_conv(cid: str):
    conversations.pop(cid, None); return {"deleted": cid}

@app.post("/api/chat")
async def chat(body: ChatIn):
    cid = body.conversation_id or str(uuid.uuid4())
    hist = conversations.setdefault(cid, [])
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

@app.post("/api/chat/stream")
async def chat_stream(body: ChatIn):
    cid = body.conversation_id or str(uuid.uuid4())
    hist = conversations.setdefault(cid, [])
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
