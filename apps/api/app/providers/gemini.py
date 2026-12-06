import os, json, httpx
from typing import AsyncIterator
from .base import BaseProvider, build_system_prompt

# Gemini via Google AI Studio (free tier). Key comes from GEMINI_API_KEY env only —
# never hardcoded, never logged. Model choice verified LIVE 2026-12-06 with Ahmed's
# AI Studio key: gemini-2.5-flash returns 404 ("no longer available to new users" —
# Google's own error points to the 3.5 Flash-Lite line), gemini-3.5-flash truncates
# (thinking tokens eat the output budget), while gemini-3.5-flash-lite returned a
# complete, coherent Tunisian Derja reply. Hence the Lite default.
DEFAULT_MODEL = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(BaseProvider):
    name = "gemini"

    def __init__(self, api_key: str | None = None, model: str | None = None, transport=None):
        self.key = api_key if api_key is not None else os.environ["GEMINI_API_KEY"]
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        self.transport = transport  # injectable httpx transport for tests (no network)

    # --- request/response mapping -------------------------------------------------
    def _payload(self, messages: list[dict], language: str = "auto") -> dict:
        contents = []
        for m in messages:
            role = "model" if m.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})
        # Mission 3: composed system prompt (routing suffix + thresholded
        # retrieval), and generation params that do not truncate mid-answer
        # (1024 was eaten by thinking tokens on the 3.5 line — see header).
        # Both knobs are env-configurable: GEMINI_MAX_TOKENS, GEMINI_TEMPERATURE.
        try:
            max_tokens = int(os.environ.get("GEMINI_MAX_TOKENS", "2048"))
        except ValueError:
            max_tokens = 2048
        try:
            temperature = float(os.environ.get("GEMINI_TEMPERATURE", "0.4"))
        except ValueError:
            temperature = 0.4
        return {
            "systemInstruction": {"parts": [{"text": build_system_prompt(messages, language)}]},
            "contents": contents,
            "generationConfig": {"maxOutputTokens": max_tokens, "temperature": temperature},
        }

    @staticmethod
    def _extract_text(data: dict) -> str:
        # AUDIT FIX (MAGO-AUD-004): `data.get("candidates", [{}])` raised IndexError
        # when the key existed but was an empty list (e.g. safety-blocked replies
        # that carry only promptFeedback). `or [{}]` covers both shapes.
        parts = (
            (data.get("candidates") or [{}])[0]
            .get("content", {})
            .get("parts", [])
        )
        return "".join(p.get("text", "") for p in parts)

    def _headers(self) -> dict:
        return {"X-Goog-Api-Key": self.key, "Content-Type": "application/json"}

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=90, transport=self.transport)

    # --- BaseProvider interface ----------------------------------------------------
    async def chat(self, messages, language="auto"):
        url = f"{BASE_URL}/models/{self.model}:generateContent"
        async with self._client() as c:
            r = await c.post(url, headers=self._headers(), json=self._payload(messages, language))
            r.raise_for_status()
            return self._extract_text(r.json())

    async def stream(self, messages, language="auto"):
        # Real streaming: Gemini :streamGenerateContent with alt=sse, parsed line by line.
        url = f"{BASE_URL}/models/{self.model}:streamGenerateContent?alt=sse"
        async with self._client() as c:
            async with c.stream("POST", url, headers=self._headers(), json=self._payload(messages, language)) as r:
                r.raise_for_status()
                async for line in r.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    chunk = line[len("data:"):].strip()
                    if not chunk or chunk == "[DONE]":
                        continue
                    try:
                        text = self._extract_text(json.loads(chunk))
                    except (json.JSONDecodeError, IndexError):
                        continue
                    if text:
                        yield text
