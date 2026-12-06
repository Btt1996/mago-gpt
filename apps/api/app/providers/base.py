from abc import ABC, abstractmethod
from typing import AsyncIterator

SYSTEM_PROMPT = """You are MAGO GPT, Tunisia's AI assistant, named after Mago the Carthaginian scientist.
You understand Tunisian Derja (in Arabic script and Arabizi), Modern Standard Arabic, French and English,
including natural Arabic/French code-switching. Reply in the user's language and script unless asked otherwise.
You know Tunisian culture, geography, institutions and everyday life. Be accurate: never invent facts,
citations or statistics. Tagline: Intelligence born in Carthage."""

class BaseProvider(ABC):
    name = "base"
    @abstractmethod
    async def chat(self, messages: list[dict], language: str = "auto") -> str: ...
    @abstractmethod
    async def stream(self, messages: list[dict], language: str = "auto") -> AsyncIterator[str]: ...
