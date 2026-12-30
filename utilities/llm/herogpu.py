"""Provide reusable hero GPULLM operations.

Import HeroGPULLMUtility from utilities.llm.herogpu.

Class:
    HeroGPULLMUtility: Provide reusable hero GPULLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.herogpu import HeroGPULLMUtility
    >>> hasattr(HeroGPULLMUtility, "API_URL")
    True
"""

import json
from typing import Any, ClassVar

from dependencies.exception import ExceptionDependency
from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


# One API for small models that each do one task, and for text models.
class HeroGPULLMUtility(ILLMUtility):
    """Provide reusable hero GPULLM operations.

    Attributes:
        provider (str): Provider.
        API_URL (ClassVar[str]): Named value for api url.
        DEFAULT_MODEL (ClassVar[str]): Named value for default model.
        TASK_PREFIX (ClassVar[str]): Named value for task prefix.
        ENVELOPE (ClassVar[frozenset[str]]): Named value for envelope.
        api_key (Any): Api key.
        model (bool): Model type used to represent stored records.

    Methods:
        generate(prompt, *, system=None, json_output=False, schema=None, max_tokens=8192) (LLMResponse): Generate hero GPULLM utility.

    Example:
        >>> from utilities.llm.herogpu import HeroGPULLMUtility
        >>> hasattr(HeroGPULLMUtility, "API_URL")
        True
    """

    provider: str = "herogpu"
    API_URL: ClassVar[str] = "https://api.herogpu.com/v1/responses"
    DEFAULT_MODEL: ClassVar[str] = "zlm-v1-iab-classify-edge"
    # Its own models, which take no instructions and always answer in JSON.
    TASK_PREFIX: ClassVar[str] = "zlm-"
    # What the API adds around an answer.
    ENVELOPE: ClassVar[frozenset[str]] = frozenset(
        {"id", "object", "created", "created_at", "model", "status", "usage"}
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize HeroGPULLMUtility with args, kwargs.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.api_key = self._require(self.api_key, "HEROGPU_API_KEY")
        self.model = self.model or first_env("HEROGPU_MODEL", default=self.DEFAULT_MODEL)

    # The API documents no limit for the length of an answer, so max_tokens is not sent.
    async def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        json_output: bool = False,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> LLMResponse:
        """Generate hero GPULLM utility.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            LLMResponse: Generate result for HeroGPULLMUtility.

        Raises:
            LLMException: Herogpu did not complete the request.
        """
        body: dict[str, Any] = {"model": self.model, "input": prompt}
        if not self.model.startswith(self.TASK_PREFIX):
            if json_output or schema is not None:
                system = self.json_instruction(system, schema)
            if system:
                body["instructions"] = system
        data = await self._post(self.API_URL, {"x-api-key": self.api_key}, body)
        if "status" in data and data["status"] not in ("completed", "success", "succeeded"):
            raise ExceptionDependency.create(LLMException, "herogpu did not complete the request")
        text = self._text(data)
        usage = self._object(data.get("usage", {}))
        return self._response(
            text=text,
            json_output=json_output,
            schema=schema,
            model=data.get("model") or self.model,
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
        )

    # A text model puts its answer in "output". A classifier can answer with the result alone.
    def _text(self, data: dict[str, Any]) -> str:
        """Return text for HeroGPULLMUtility.

        Args:
            data (dict[str, Any]): Input data for this operation.

        Returns:
            str: Text result for HeroGPULLMUtility.

        Raises:
            LLMException: Herogpu returned no output.
        """
        if "output" not in data:
            if not self.model.startswith(self.TASK_PREFIX):
                raise ExceptionDependency.create(LLMException, "herogpu returned no output")
            result = {name: value for name, value in data.items() if name not in self.ENVELOPE}
            return json.dumps(result, ensure_ascii=False) if result else ""
        return "".join(
            self._text_part(part.get("text"))
            for item in self._objects(data["output"])
            if item.get("type") == "message"
            for part in self._objects(item.get("content"))
            if part.get("type") == "output_text"
        )
