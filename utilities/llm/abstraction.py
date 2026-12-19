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
        return self.parse_json(response.text)

    def parse_json(self, text: str) -> Any:
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.DOTALL)
        try:
            return json.loads(fenced.group(1) if fenced else text)
        except ValueError as exc:
            raise LLMException(f"{self.provider} did not return valid JSON") from exc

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
            return response.json()
        except httpx.HTTPStatusError as exc:
            self.logger.error("{} returned {}: {}", self.provider, response.status_code, response.text[:500])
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
