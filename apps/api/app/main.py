import os, json, uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

def get_provider():
    if os.environ.get("GEMINI_API_KEY"):
        from .providers.gemini import GeminiProvider; return GeminiProvider()
    if os.environ.get("HUGGINGFACE_API_TOKEN"):
        from .providers.huggingface import HuggingFaceProvider; return HuggingFaceProvider()
    if os.environ.get("OPENAI_API_KEY"):
        from .providers.openai_compatible import OpenAICompatibleProvider; return OpenAICompatibleProvider()
    from .providers.demo import DemoProvider; return DemoProvider()

app = FastAPI(title="MAGO GPT API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
provider = get_provider()
conversations: dict[str, list[dict]] = {}  # in-memory; DATABASE_URL accepted for future Postgres path

class ChatIn(BaseModel):
    message: str
    conversation_id: str | None = None
    language: str = "auto"
class ConvIn(BaseModel):
    title: str = "New conversation"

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
    reply = await provider.chat(hist, body.language)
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
        async for tok in provider.stream(hist, body.language):
            full += tok
            yield f"data: {json.dumps({'token': tok})}\n\n"
        hist.append({"role": "assistant", "content": full})
        yield f"data: {json.dumps({'done': True, 'conversation_id': cid})}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")
