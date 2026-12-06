# MAGO GPT — Architecture

```
apps/web (Next.js)  --SSE/JSON-->  apps/api (FastAPI)  -->  Provider interface
                                                              ├─ DemoProvider (offline default)
                                                              ├─ HuggingFaceProvider (HF_MODEL)
                                                              └─ OpenAICompatibleProvider
corpus/    data pipeline (clean.py) -> JSONL per corpus/data/schema.json
benchmark/ evaluate.py -> any provider via the same interface
training/  train_lora.py (PEFT) consumes corpus JSONL + configs/lora_config.yaml
```

## Principles
- **Provider modularity:** no provider-specific code outside `apps/api/app/providers/`. Selection is by env vars only (`HUGGINGFACE_API_TOKEN`, `OPENAI_API_KEY`), falling back to demo.
- **No DB required:** conversations are in-memory by default; `DATABASE_URL` is accepted for the Postgres path (docker-compose ships pgvector). The MVP keeps working with zero infrastructure.
- **Secrets:** env only, `.env` git-ignored, `.env.example` carries no real values.
- **Streaming:** `/api/chat/stream` emits SSE `data: {token}` frames then a `done` frame.
- **Future:** CARTA-style expansion points (API product, voice STT/TTS, RAG with pgvector, agents) are interfaces, not built yet — deliberately.
