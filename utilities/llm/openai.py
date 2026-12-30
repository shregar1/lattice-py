from typing import Any

from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class OpenAILLMUtility(ILLMUtility):
    provider: str = "openai"
    api_url: str = "https://api.openai.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("OPENAI_API_KEY",)
    default_model: str = "gpt-4o-mini"
    max_tokens_field: str = "max_completion_tokens"

    def __init__(self, *args: Any, temperature: float | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.api_key = self._require(self.api_key, *self.key_names)
        self.model = self.model or first_env(f"{self.provider.upper()}_MODEL", default=self.default_model)
        self.temperature = temperature

    def _url(self) -> str:
        return self.api_url

    def _headers(self) -> dict[str, str]:
        return {"authorization": f"Bearer {self.api_key}"}

    async def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        json_output: bool = False,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> LLMResponse:
        json_output = json_output or schema is not None
        if json_output:
            system = self.json_instruction(system, schema)
        messages = [{"role": "system", "content": system}] if system else []
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [*messages, {"role": "user", "content": prompt}],
            self.max_tokens_field: max_tokens,
        }
        if json_output:
            body["response_format"] = {"type": "json_object"}
        if self.temperature is not None:
            body["temperature"] = self.temperature
        data = await self._post(self._url(), self._headers(), body)
        choices = self._objects(data.get("choices"))
        if not choices:
            raise LLMException(f"{self.provider} returned no choices")
        choice = choices[0]
        text = self._object(choice.get("message")).get("content")
        if json_output and choice.get("finish_reason") == "length":
            raise LLMException(f"{self.provider} ran out of tokens before finishing the JSON")
        usage = self._object(data.get("usage", {}))
        return self._response(
            text=text,
            json_output=json_output,
            schema=schema,
            model=data.get("model") or self.model,
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
        )


class AzureOpenAILLMUtility(OpenAILLMUtility):
    provider: str = "azure_openai"
    key_names: tuple[str, ...] = ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_KEY")

    def __init__(self, *args: Any, endpoint: str | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.endpoint = self._require(endpoint, "AZURE_OPENAI_ENDPOINT").rstrip("/")
        self.model = self._require(kwargs.get("model"), "AZURE_OPENAI_DEPLOYMENT")
        self.api_version = first_env("AZURE_OPENAI_API_VERSION", default="2024-10-21")

    def _url(self) -> str:
        return (
            f"{self.endpoint}/openai/deployments/{self.model}/chat/completions?api-version={self.api_version}"
        )

    def _headers(self) -> dict[str, str]:
        return {"api-key": self.api_key}
