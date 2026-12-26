import json
from typing import Any, ClassVar

from utilities.env import first_env
from utilities.llm.abstraction import ILLMUtility, LLMException, LLMResponse


# One API for small models that each do one task, and for text models.
class HeroGPULLMUtility(ILLMUtility):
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
        body: dict[str, Any] = {"model": self.model, "input": prompt}
        if not self.model.startswith(self.TASK_PREFIX):
            if json_output or schema is not None:
                system = self.json_instruction(system, schema)
            if system:
                body["instructions"] = system
        data = await self._post(self.API_URL, {"x-api-key": self.api_key}, body)
        if "status" in data and data["status"] not in ("completed", "success", "succeeded"):
            raise LLMException("herogpu did not complete the request")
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
        if "output" not in data:
            if not self.model.startswith(self.TASK_PREFIX):
                raise LLMException("herogpu returned no output")
            result = {name: value for name, value in data.items() if name not in self.ENVELOPE}
            return json.dumps(result, ensure_ascii=False) if result else ""
        return "".join(
            self._text_part(part.get("text"))
            for item in self._objects(data["output"])
            if item.get("type") == "message"
            for part in self._objects(item.get("content"))
            if part.get("type") == "output_text"
        )
