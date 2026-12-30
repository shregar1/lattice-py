from collections.abc import Awaitable, Callable, Sequence
from dataclasses import replace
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
        async def attempt(llm: ILLMUtility) -> LLMResponse:
            response = await llm.generate(prompt, **options)
            schema = options.get("schema")
            if options.get("json_output") or schema is not None:
                return replace(response, data=self.json_data(response, schema))
            return response

        return await self._first(attempt)

    async def _first(self, call: Callable[[ILLMUtility], Awaitable[Any]]) -> Any:
        failures = []
        for llm in self.providers:
            try:
                return await call(llm)
            except LLMException as exc:
                self.logger.warning(f"LLM provider {llm.provider} failed: {exc.message}")
                failures.append(exc.message)
        raise LLMException("Every LLM provider failed: " + "; ".join(failures))
