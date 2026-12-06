# MAGO GPT — Architecture

```
apps/web (Next.js)  --SSE/JSON-->  apps/api (FastAPI)  -->  Provider interface
                                                              ├─ DemoProvider (offline default)
                                                              ├─ GeminiProvider (GEMINI_API_KEY — primary live provider)
                                                              ├─ HuggingFaceProvider (HF_MODEL)
                                                              └─ OpenAICompatibleProvider
corpus/    data pipeline (clean.py) -> JSONL per corpus/data/schema.json
benchmark/ evaluate.py -> any provider via the same interface
training/  train_lora.py (PEFT) consumes corpus JSONL + configs/lora_config.yaml
```

## Principles
- **Provider modularity:** no provider-specific code outside `apps/api/app/providers/`. Selection is by env vars only (`GEMINI_API_KEY` first, then `HUGGINGFACE_API_TOKEN`, then `OPENAI_API_KEY`), falling back to demo.
- **No DB required:** conversations are in-memory by default. A Postgres path is planned (docker-compose ships pgvector) but the API does **not** read `DATABASE_URL` yet — the variable is currently ignored (audit MAGO-AUD-014).
- **Secrets:** env only, `.env` git-ignored, `.env.example` carries no real values.
- **Streaming:** `/api/chat/stream` emits SSE `data: {token}` frames then a `done` frame.
- **Future:** expansion points (API product, voice STT/TTS, RAG with pgvector, agents) are interfaces, not built yet — deliberately.
