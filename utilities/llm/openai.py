"""Define openai llm utilities types.

Import OpenAILLMUtility, AzureOpenAILLMUtility from utilities.llm.openai.

Class:
    OpenAILLMUtility: Provide reusable open AILLM operations.
    AzureOpenAILLMUtility: Provide reusable azure open AILLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.openai import OpenAILLMUtility
    >>> from inspect import signature
    >>> 'prompt' in signature(OpenAILLMUtility.generate).parameters
    True
"""

from typing import Any

from dependencies.exception import ExceptionDependency
from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


class OpenAILLMUtility(ILLMUtility):
    """Provide reusable open AILLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.
        api_key (Any): Api key.
        model (bool): Model type used to represent stored records.
        temperature (float | None): Temperature.

    Methods:
        generate(prompt, *, system=None, json_output=False, schema=None, max_tokens=8192) (LLMResponse): Generate open AILLM utility.

    Example:
        >>> from utilities.llm.openai import OpenAILLMUtility
        >>> from inspect import signature
        >>> 'prompt' in signature(OpenAILLMUtility.generate).parameters
        True
    """

    provider: str = "openai"
    api_url: str = "https://api.openai.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("OPENAI_API_KEY",)
    default_model: str = "gpt-4o-mini"
    max_tokens_field: str = "max_completion_tokens"

    def __init__(self, *args: Any, temperature: float | None = None, **kwargs: Any) -> None:
        """Initialize OpenAILLMUtility with args, temperature, kwargs.

        Args:
            args (Any): Additional positional arguments.
            temperature (float | None): Temperature.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.api_key = self._require(self.api_key, *self.key_names)
        self.model = self.model or first_env(f"{self.provider.upper()}_MODEL", default=self.default_model)
        self.temperature = temperature

    def _url(self) -> str:
        """Return url for OpenAILLMUtility.

        Args:
            None.

        Returns:
            str: Api url returned to the caller.

        Raises:
            None.
        """
        return self.api_url

    def _headers(self) -> dict[str, str]:
        """Return headers for OpenAILLMUtility.

        Args:
            None.

        Returns:
            dict[str, str]: Headers result for OpenAILLMUtility.

        Raises:
            None.
        """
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
        """Generate open AILLM utility.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            LLMResponse: Generate result for OpenAILLMUtility.

        Raises:
            LLMException: Self.provider returned no choices. Self.provider ran out of tokens before finishing the JSON.
        """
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
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned no choices")
        choice = choices[0]
        text = self._object(choice.get("message")).get("content")
        if json_output and choice.get("finish_reason") == "length":
            raise ExceptionDependency.create(
                LLMException, f"{self.provider} ran out of tokens before finishing the JSON"
            )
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
    """Provide reusable azure open AILLM operations.

    Attributes:
        provider (str): Provider.
        key_names (tuple[str, ...]): Key names.
        endpoint (Any): Endpoint.
        model (Any): Model type used to represent stored records.
        api_version (Any): Api version.

    Methods:
        None.

    Example:
        >>> from utilities.llm.openai import AzureOpenAILLMUtility
        >>> from inspect import signature
        >>> 'args' in signature(AzureOpenAILLMUtility).parameters
        True
    """

    provider: str = "azure_openai"
    key_names: tuple[str, ...] = ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_KEY")

    def __init__(self, *args: Any, endpoint: str | None = None, **kwargs: Any) -> None:
        """Initialize AzureOpenAILLMUtility with args, endpoint, kwargs.

        Args:
            args (Any): Additional positional arguments.
            endpoint (str | None): Endpoint.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.endpoint = self._require(endpoint, "AZURE_OPENAI_ENDPOINT").rstrip("/")
        self.model = self._require(kwargs.get("model"), "AZURE_OPENAI_DEPLOYMENT")
        self.api_version = first_env("AZURE_OPENAI_API_VERSION", default="2024-10-21")

    def _url(self) -> str:
        """Return url for AzureOpenAILLMUtility.

        Args:
            None.

        Returns:
            str: Url result for AzureOpenAILLMUtility.

        Raises:
            None.
        """
        return (
            f"{self.endpoint}/openai/deployments/{self.model}/chat/completions?api-version={self.api_version}"
        )

    def _headers(self) -> dict[str, str]:
        """Return headers for AzureOpenAILLMUtility.

        Args:
            None.

        Returns:
            dict[str, str]: Headers result for AzureOpenAILLMUtility.

        Raises:
            None.
        """
        return {"api-key": self.api_key}
