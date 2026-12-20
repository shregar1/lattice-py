from typing import Final

from constants.abstraction import IConstant


class LLMProvider(IConstant):
    ANTHROPIC: Final[str] = "anthropic"
    OPENAI: Final[str] = "openai"
    OPENROUTER: Final[str] = "openrouter"
    VERCEL: Final[str] = "vercel"

    @property
    def entity(self) -> str:
        return "LLMProvider"
