"""Provide reusable claude LLM operations.

Import ClaudeLLMUtility from utilities.llm.claude.

Class:
    ClaudeLLMUtility: Provide reusable claude LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.claude import ClaudeLLMUtility
    >>> hasattr(ClaudeLLMUtility, "API_URL")
    True
"""

from typing import Any

from dependencies.exception import ExceptionDependency
from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class ClaudeLLMUtility(ILLMUtility):
    """Provide reusable claude LLM operations.

    Attributes:
        provider (str): Provider.
        API_URL (str): Named value for api url.
        API_VERSION (str): Named value for api version.
        DEFAULT_MODEL (str): Named value for default model.
        api_key (Any): Api key.
        model (bool): Model type used to represent stored records.

    Methods:
        generate(prompt, *, system=None, json_output=False, schema=None, max_tokens=8192) (LLMResponse): Generate claude LLM utility.

    Example:
        >>> from utilities.llm.claude import ClaudeLLMUtility
        >>> hasattr(ClaudeLLMUtility, "API_URL")
        True
    """

    provider: str = "claude"
    API_URL: str = "https://api.anthropic.com/v1/messages"
    API_VERSION: str = "2026-10-21"
    DEFAULT_MODEL: str = "claude-opus-5-5"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize ClaudeLLMUtility with args, kwargs.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.api_key = self._require(self.api_key, "ANTHROPIC_API_KEY", "CLAUDE_API_KEY")
        self.model = self.model or first_env("CLAUDE_MODEL", "ANTHROPIC_MODEL", default=self.DEFAULT_MODEL)

    async def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        json_output: bool = False,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> LLMResponse:
        # max_tokens covers thinking as well as the answer.
        """Generate claude LLM utility.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            LLMResponse: Generate result for ClaudeLLMUtility.

        Raises:
            LLMException: Claude declined the request. Claude ran out of tokens before finishing the JSON.
        """
        body: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if schema is not None:
            body["output_config"] = {"format": {"type": "json_schema", "schema": schema}}
        elif json_output:
            system = self.json_instruction(system, None)
        if system:
            body["system"] = system
        data = await self._post(
            self.API_URL, {"x-api-key": self.api_key, "anthropic-version": self.API_VERSION}, body
        )
        stop_reason = data.get("stop_reason")
        if stop_reason == "refusal":
            raise ExceptionDependency.create(LLMException, "claude declined the request")
        if stop_reason == "max_tokens" and (json_output or schema is not None):
            raise ExceptionDependency.create(
                LLMException, "claude ran out of tokens before finishing the JSON"
            )
        # Thinking blocks can come first, so pick blocks by type.
        text = "".join(
            self._text_part(block.get("text"))
            for block in self._objects(data.get("content"))
            if block.get("type") == "text"
        )
        usage = self._object(data.get("usage", {}))
        return self._response(
            text=text,
            json_output=json_output,
            schema=schema,
            model=data.get("model") or self.model,
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
        )
