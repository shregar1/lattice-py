from typing import Any

from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class ClaudeLLMUtility(ILLMUtility):
    provider: str = "claude"
    API_URL: str = "https://api.anthropic.com/v1/messages"
    API_VERSION: str = "2026-10-21"
    DEFAULT_MODEL: str = "claude-opus-5-5"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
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
            raise LLMException("claude declined the request")
        if stop_reason == "max_tokens" and (json_output or schema is not None):
            raise LLMException("claude ran out of tokens before finishing the JSON")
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
