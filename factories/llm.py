from typing import Any

from constants.llm import LLMProvider
from factories.abstraction import IFactory
from services.llm.abstraction import ILLMClientService
from services.llm.anthropic import AnthropicClientService
from services.llm.herogpu import HeroGPUClientService
from services.llm.openai import OpenAIClientService
from services.llm.openrouter import OpenRouterClientService
from services.llm.vercel import VercelClientService


# LLMFactory().get_instance(LLMProvider.ANTHROPIC) gives the client for that provider. Only the
# one asked for is built, so the others need no key.
class LLMFactory(IFactory[ILLMClientService]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            LLMProvider.ANTHROPIC: AnthropicClientService,
            LLMProvider.HEROGPU: HeroGPUClientService,
            LLMProvider.OPENAI: OpenAIClientService,
            LLMProvider.OPENROUTER: OpenRouterClientService,
            LLMProvider.VERCEL: VercelClientService,
        }
