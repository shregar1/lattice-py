import json
import re
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx

from exceptions.http import BadGatewayException
from utilities.abstraction import IUtility
from utilities.env import first_env


class LLMException(BadGatewayException):
    key = "LLM_FAILED"


@dataclass(frozen=True)
class LLMResponse:
    text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    data: Any = None


class ILLMUtility(IUtility):
    provider: str = ""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 120.0,
        transport: httpx.AsyncBaseTransport | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        json_output: bool = False,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> LLMResponse:
        pass

    async def generate_json(
        self,
        prompt: str,
        *,
        system: str | None = None,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> Any:
        response = await self.generate(
            prompt, system=system, json_output=True, schema=schema, max_tokens=max_tokens
        )
        return self.json_data(response, schema)

    def json_data(self, response: LLMResponse, schema: dict[str, Any] | None) -> Any:
        # A supplied data object is not proof that a custom client validated the response.
        parsed = self.parse_json(response.text, schema)
        if response.data is not None and response.data != parsed:
            raise LLMException(f"{self.provider} returned inconsistent JSON and text")
        return parsed

    def parse_json(self, text: str, schema: dict[str, Any] | None = None) -> Any:
        if not isinstance(text, str):
            raise LLMException(f"{self.provider} did not return text")
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.DOTALL)
        try:
            data = json.loads(fenced.group(1) if fenced else text)
            # Python's JSON decoder accepts NaN and infinities.
            json.dumps(data, allow_nan=False)
        except (ValueError, RecursionError) as exc:
            raise LLMException(f"{self.provider} did not return valid JSON") from exc
        if schema is not None:
            from jsonschema import SchemaError, ValidationError
            from jsonschema.validators import validator_for
            from referencing import Registry
            from referencing.exceptions import Unresolvable

            try:
                validator = validator_for(schema)
                validator.check_schema(schema)
                # Resolve local definitions only. A caller-supplied schema must never trigger network I/O.
                validator(schema, registry=Registry()).validate(data)
            except ValidationError as exc:
                raise LLMException(f"{self.provider} returned JSON outside the requested schema") from exc
            except (SchemaError, Unresolvable, RecursionError) as exc:
                raise ValueError("Invalid or unresolved response schema") from exc
        return data

    def _object(self, value: Any) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise LLMException(f"{self.provider} returned an invalid object")
        return value

    def _objects(self, value: Any) -> list[dict[str, Any]]:
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            raise LLMException(f"{self.provider} returned an invalid list")
        return value

    def _text_part(self, value: Any) -> str:
        if not isinstance(value, str):
            raise LLMException(f"{self.provider} returned a non-text message")
        return value

    def _response(
        self,
        *,
        text: str,
        model: str,
        input_tokens: int | None,
        output_tokens: int | None,
        json_output: bool,
        schema: dict[str, Any] | None,
    ) -> LLMResponse:
        if not self._text_part(text).strip():
            raise LLMException(f"{self.provider} returned no text")
        if not isinstance(model, str) or not model.strip():
            raise LLMException(f"{self.provider} returned an invalid model")
        for count in (input_tokens, output_tokens):
            if count is not None and (type(count) is not int or count < 0):
                raise LLMException(f"{self.provider} returned invalid token usage")
        data = self.parse_json(text, schema) if json_output or schema is not None else None
        return LLMResponse(text, self.provider, model, input_tokens, output_tokens, data)

    @staticmethod
    def json_instruction(system: str | None, schema: dict[str, Any] | None) -> str:
        instruction = "Respond with one valid JSON object only, without markdown or explanations."
        if schema:
            instruction += f" It must match this JSON schema: {json.dumps(schema)}"
        return f"{system}\n\n{instruction}" if system else instruction

    async def _post(self, url: str, headers: dict[str, str], body: dict[str, Any]) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, transport=self.transport) as client:
                response = await client.post(url, json=body, headers=headers)
            response.raise_for_status()
            data = self._object(response.json())
            if data.get("error") is not None:
                raise LLMException(f"{self.provider} returned an error")
            return data
        except httpx.HTTPStatusError as exc:
            self.logger.error(f"{self.provider} returned HTTP {response.status_code}")
            raise LLMException(f"{self.provider} returned HTTP {response.status_code}") from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise LLMException(f"{self.provider} request failed: {type(exc).__name__}") from exc

    def _require(self, value: str | None, *names: str) -> str:
        value = value or first_env(*names)
        if not value:
            raise RuntimeError(f"Set {' or '.join(names)} to use {self.provider}")
        return value

    @property
    def entity(self) -> str:
        return type(self).__name__
