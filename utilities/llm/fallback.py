"""Provide reusable fallback LLM operations.

Import FallbackLLMUtility from utilities.llm.fallback.

Class:
    FallbackLLMUtility: Provide reusable fallback LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.fallback import FallbackLLMUtility
    >>> from inspect import signature
    >>> 'prompt' in signature(FallbackLLMUtility.generate).parameters
    True
"""

from collections.abc import Awaitable, Callable, Sequence
from dataclasses import replace
from typing import Any

from dependencies.exception import ExceptionDependency
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class FallbackLLMUtility(ILLMUtility):
    """Provide reusable fallback LLM operations.

    Attributes:
        provider (str): Provider.
        providers (list): Providers.

    Methods:
        generate(prompt, **options) (LLMResponse): Generate fallback LLM utility.

    Example:
        >>> from utilities.llm.fallback import FallbackLLMUtility
        >>> from inspect import signature
        >>> 'prompt' in signature(FallbackLLMUtility.generate).parameters
        True
    """

    provider: str = "fallback"

    def __init__(self, providers: Sequence[ILLMUtility], *args: Any, **kwargs: Any) -> None:
        """Initialize FallbackLLMUtility with providers, args, kwargs.

        Args:
            providers (Sequence[ILLMUtility]): Providers.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            ValueError: At least one LLM provider is required.
        """
        super().__init__(*args, **kwargs)
        if not providers:
            raise ValueError("At least one LLM provider is required")
        self.providers = list(providers)

    async def generate(self, prompt: str, **options: Any) -> LLMResponse:
        """Generate fallback LLM utility.

        Args:
            prompt (str): Prompt.
            options (Any): Options controlling the operation.

        Returns:
            LLMResponse: Generate result for FallbackLLMUtility.

        Raises:
            None.
        """

        async def attempt(llm: ILLMUtility) -> LLMResponse:
            """Return attempt.

            Args:
                llm (ILLMUtility): Injected ILLM utility.

            Returns:
                LLMResponse: Attempt result.

            Raises:
                None.
            """
            response = await llm.generate(prompt, **options)
            schema = options.get("schema")
            if options.get("json_output") or schema is not None:
                return replace(response, data=self.json_data(response, schema))
            return response

        return await self._first(attempt)

    async def _first(self, call: Callable[[ILLMUtility], Awaitable[Any]]) -> Any:
        """Return first for FallbackLLMUtility.

        Args:
            call (Callable[[ILLMUtility], Awaitable[Any]]): Call.

        Returns:
            Any: First result for FallbackLLMUtility.

        Raises:
            LLMException: The operation reports LLM exception.
        """
        failures = []
        for llm in self.providers:
            try:
                return await call(llm)
            except LLMException as exc:
                self.logger.warning(f"LLM provider {llm.provider} failed: {exc.message}")
                failures.append(exc.message)
        raise ExceptionDependency.create(LLMException, "Every LLM provider failed: " + "; ".join(failures))
