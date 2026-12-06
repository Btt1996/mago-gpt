import os, httpx
from typing import AsyncIterator
from .base import BaseProvider, build_system_prompt

class OpenAICompatibleProvider(BaseProvider):
    name = "openai_compatible"
    def __init__(self):
        self.key = os.environ["OPENAI_API_KEY"]
        self.base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    async def chat(self, messages, language="auto"):
        msgs = [{"role":"system","content":build_system_prompt(messages, language)}] + messages
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(f"{self.base}/chat/completions",
                             headers={"Authorization": f"Bearer {self.key}"},
                             json={"model": self.model, "messages": msgs})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    async def stream(self, messages, language="auto"):
        text = await self.chat(messages, language)
        for i in range(0, len(text), 12): yield text[i:i+12]
