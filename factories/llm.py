from typing import Any

from factories.abstraction import IFactory
from utilities.env import first_env
from utilities.llm import (
    AzureOpenAILLMUtility,
    ClaudeLLMUtility,
    DeepSeekLLMUtility,
    FallbackLLMUtility,
    GeminiLLMUtility,
    GLMLLMUtility,
    GrokLLMUtility,
    ILLMUtility,
    KimiLLMUtility,
    MiniMaxLLMUtility,
    NemotronLLMUtility,
    OpenAILLMUtility,
    OpenRouterLLMUtility,
    VercelGatewayLLMUtility,
    XiaomiLLMUtility,
)


class LLMFactory(IFactory[ILLMUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            provider.provider: provider
            for provider in (
                AzureOpenAILLMUtility,
                ClaudeLLMUtility,
                DeepSeekLLMUtility,
                GeminiLLMUtility,
                GLMLLMUtility,
                GrokLLMUtility,
                KimiLLMUtility,
                MiniMaxLLMUtility,
                NemotronLLMUtility,
                OpenAILLMUtility,
                OpenRouterLLMUtility,
                VercelGatewayLLMUtility,
                XiaomiLLMUtility,
            )
        }

    def get_instance(self, key: str, *args: Any, **kwargs: Any) -> ILLMUtility:
        # A key is "provider" or "provider:model".
        name, _, model = key.partition(":")
        if model.strip():
            kwargs["model"] = model.strip()
        return super().get_instance(name, *args, **kwargs)

    def get_default(self, primary: str | None = None, fallbacks: str | None = None) -> ILLMUtility:
        primary = primary or first_env("LLM_PROVIDER", default="claude")
        fallbacks = fallbacks if fallbacks is not None else first_env("LLM_FALLBACKS", default="")
        keys = [primary, *(key.strip() for key in fallbacks.split(",") if key.strip())]
        providers = [self.get_instance(key) for key in keys]
        return providers[0] if len(providers) == 1 else FallbackLLMUtility(providers)
