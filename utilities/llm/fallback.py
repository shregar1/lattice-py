from collections.abc import Awaitable, Callable, Sequence
from typing import Any

from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class FallbackLLMUtility(ILLMUtility):
    provider: str = "fallback"

    def __init__(self, providers: Sequence[ILLMUtility], *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if not providers:
            raise ValueError("At least one LLM provider is required")
        self.providers = list(providers)

    async def generate(self, prompt: str, **options: Any) -> LLMResponse:
        return await self._first(lambda llm: llm.generate(prompt, **options))

    async def generate_json(self, prompt: str, **options: Any) -> Any:
        # Invalid JSON from one provider also moves on to the next.
        return await self._first(lambda llm: llm.generate_json(prompt, **options))

    async def _first(self, call: Callable[[ILLMUtility], Awaitable[Any]]) -> Any:
        failures = []
        for llm in self.providers:
            try:
                return await call(llm)
            except LLMException as exc:
                self.logger.warning("LLM provider {} failed: {}", llm.provider, exc.message)
                failures.append(exc.message)
        raise LLMException("Every LLM provider failed: " + "; ".join(failures))
