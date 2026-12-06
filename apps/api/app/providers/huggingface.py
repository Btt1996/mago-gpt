import os, httpx
from typing import AsyncIterator
from .base import BaseProvider, build_system_prompt

class HuggingFaceProvider(BaseProvider):
    name = "huggingface"
    def __init__(self):
        self.token = os.environ["HUGGINGFACE_API_TOKEN"]
        self.model = os.environ.get("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct")
        self.url = f"https://api-inference.huggingface.co/models/{self.model}/v1/chat/completions"
    def _msgs(self, messages, language="auto"):
        return [{"role":"system","content":build_system_prompt(messages, language)}] + messages
    async def chat(self, messages, language="auto"):
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(self.url, headers={"Authorization": f"Bearer {self.token}"},
                             json={"model": self.model, "messages": self._msgs(messages, language)})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    async def stream(self, messages, language="auto"):
        text = await self.chat(messages, language)
        for i in range(0, len(text), 12): yield text[i:i+12]
