from typing import Any

from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class GeminiLLMUtility(ILLMUtility):
    provider: str = "gemini"
    API_URL: str = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    DEFAULT_MODEL: str = "gemini-2.5-flash"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.api_key = self._require(self.api_key, "GEMINI_API_KEY")
        self.model = self.model or first_env("GEMINI_MODEL", default=self.DEFAULT_MODEL)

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
        config: dict[str, Any] = {"maxOutputTokens": max_tokens}
        if json_output:
            config["responseMimeType"] = "application/json"
        if schema is not None:
            config["responseSchema"] = schema
        body: dict[str, Any] = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": config}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        data = await self._post(self.API_URL.format(model=self.model), {"x-goog-api-key": self.api_key}, body)
        candidates = self._objects(data.get("candidates"))
        if not candidates:
            raise LLMException("gemini returned no candidates")
        candidate = candidates[0]
        parts = self._objects(self._object(candidate.get("content")).get("parts"))
        text = "".join(self._text_part(part.get("text", "")) for part in parts if not part.get("thought"))
        if json_output and candidate.get("finishReason") == "MAX_TOKENS":
            raise LLMException("gemini ran out of tokens before finishing the JSON")
        usage = self._object(data.get("usageMetadata", {}))
        return self._response(
            text=text,
            json_output=json_output,
            schema=schema,
            model=self.model,
            input_tokens=usage.get("promptTokenCount"),
            output_tokens=usage.get("candidatesTokenCount"),
        )
