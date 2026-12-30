"""Provide reusable gemini LLM operations.

Import GeminiLLMUtility from utilities.llm.gemini.

Class:
    GeminiLLMUtility: Provide reusable gemini LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.gemini import GeminiLLMUtility
    >>> hasattr(GeminiLLMUtility, "API_URL")
    True
"""

from typing import Any

from dependencies.exception import ExceptionDependency
from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class GeminiLLMUtility(ILLMUtility):
    """Provide reusable gemini LLM operations.

    Attributes:
        provider (str): Provider.
        API_URL (str): Named value for api url.
        DEFAULT_MODEL (str): Named value for default model.
        api_key (Any): Api key.
        model (bool): Model type used to represent stored records.

    Methods:
        generate(prompt, *, system=None, json_output=False, schema=None, max_tokens=8192) (LLMResponse): Generate gemini LLM utility.

    Example:
        >>> from utilities.llm.gemini import GeminiLLMUtility
        >>> hasattr(GeminiLLMUtility, "API_URL")
        True
    """

    provider: str = "gemini"
    API_URL: str = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    DEFAULT_MODEL: str = "gemini-2.5-flash"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize GeminiLLMUtility with args, kwargs.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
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
        """Generate gemini LLM utility.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            LLMResponse: Generate result for GeminiLLMUtility.

        Raises:
            LLMException: Gemini returned no candidates. Gemini ran out of tokens before finishing the JSON.
        """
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
            raise ExceptionDependency.create(LLMException, "gemini returned no candidates")
        candidate = candidates[0]
        parts = self._objects(self._object(candidate.get("content")).get("parts"))
        text = "".join(self._text_part(part.get("text", "")) for part in parts if not part.get("thought"))
        if json_output and candidate.get("finishReason") == "MAX_TOKENS":
            raise ExceptionDependency.create(
                LLMException, "gemini ran out of tokens before finishing the JSON"
            )
        usage = self._object(data.get("usageMetadata", {}))
        return self._response(
            text=text,
            json_output=json_output,
            schema=schema,
            model=self.model,
            input_tokens=usage.get("promptTokenCount"),
            output_tokens=usage.get("candidatesTokenCount"),
        )
