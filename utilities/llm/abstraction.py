"""Define the common interface for utilities.llm.

Extend LLMException when adding implementations to utilities.llm.

Class:
    LLMException: Report a LLM failure.
    LLMResponse: Define LLM response for abstraction.
    ILLMUtility: Define the shared LLM utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.abstraction import LLMException
    >>> LLMException.__name__
    'LLMException'
"""

import httpx
import json
import re
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import BadGatewayException
from utilities.abstraction import IUtility
from utilities.env import first_env


class LLMException(BadGatewayException):
    """Report a LLM failure.

    Attributes:
        key (str): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from utilities.llm.abstraction import LLMException
        >>> LLMException.__name__
        'LLMException'
    """

    key = "LLM_FAILED"


@dataclass(frozen=True)
class LLMResponse:
    """Define LLM response for abstraction.

    Attributes:
        text (str): Text.
        provider (str): Provider.
        model (str): Model type used to represent stored records.
        input_tokens (int | None): Input tokens.
        output_tokens (int | None): Output tokens.
        data (Any): Input data for this operation.

    Methods:
        None.

    Example:
        None.
    """

    text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    data: Any = None


class ILLMUtility(IUtility):
    """Define the shared LLM utility contract.

    Attributes:
        provider (str): Provider.
        api_key (str | None): Api key.
        model (str | None): Model type used to represent stored records.
        timeout_seconds (float): Timeout seconds.
        transport (httpx.AsyncBaseTransport | None): Transport.
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate(prompt, *, system=None, json_output=False, schema=None, max_tokens=8192) (LLMResponse): Generate ILLM utility.
        generate_json(prompt, *, system=None, schema=None, max_tokens=8192) (Any): Generate json.
        json_data(response, schema) (Any): Return json data for ILLMUtility.
        parse_json(text, schema=None) (Any): Parse json.
        json_instruction(system, schema) (str): Return json instruction for ILLMUtility.

    Example:
        >>> from utilities.llm.abstraction import ILLMUtility
        >>> from inspect import signature
        >>> 'prompt' in signature(ILLMUtility.generate).parameters
        True
    """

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
        """Initialize ILLMUtility.

        Args:
            api_key (str | None): Api key.
            model (str | None): Model type used to represent stored records.
            timeout_seconds (float): Timeout seconds.
            transport (httpx.AsyncBaseTransport | None): Transport.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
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
        """Generate ILLM utility.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            LLMResponse: Generate result for ILLMUtility.

        Raises:
            None.
        """

    async def generate_json(
        self,
        prompt: str,
        *,
        system: str | None = None,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 8192,
    ) -> Any:
        """Generate json.

        Args:
            prompt (str): Prompt.
            system (str | None): System.
            schema (dict[str, Any] | None): Expected structure of the data.
            max_tokens (int): Max tokens.

        Returns:
            Any: Json returned to the caller.

        Raises:
            None.
        """
        response = await self.generate(
            prompt, system=system, json_output=True, schema=schema, max_tokens=max_tokens
        )
        return self.json_data(response, schema)

    def json_data(self, response: LLMResponse, schema: dict[str, Any] | None) -> Any:
        # A supplied data object is not proof that a custom client validated the response.
        """Return json data for ILLMUtility.

        Args:
            response (LLMResponse): Response sent to the caller.
            schema (dict[str, Any] | None): Expected structure of the data.

        Returns:
            Any: Parsed returned to the caller.

        Raises:
            LLMException: Self.provider returned inconsistent JSON and text.
        """
        parsed = self.parse_json(response.text, schema)
        if response.data is not None and response.data != parsed:
            raise ExceptionDependency.create(
                LLMException, f"{self.provider} returned inconsistent JSON and text"
            )
        return parsed

    def parse_json(self, text: str, schema: dict[str, Any] | None = None) -> Any:
        """Parse json.

        Args:
            text (str): Text.
            schema (dict[str, Any] | None): Expected structure of the data.

        Returns:
            Any: Data returned to the caller.

        Raises:
            LLMException: Self.provider did not return text. Self.provider did not return valid JSON. Self.provider returned JSON outside the requested schema.
            ValueError: Invalid or unresolved response schema.
        """
        if not isinstance(text, str):
            raise ExceptionDependency.create(LLMException, f"{self.provider} did not return text")
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.DOTALL)
        try:
            data = json.loads(fenced.group(1) if fenced else text)
            # Python's JSON decoder accepts NaN and infinities.
            json.dumps(data, allow_nan=False)
        except (ValueError, RecursionError) as exc:
            raise ExceptionDependency.create(
                LLMException, f"{self.provider} did not return valid JSON"
            ) from exc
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
                raise ExceptionDependency.create(
                    LLMException, f"{self.provider} returned JSON outside the requested schema"
                ) from exc
            except (SchemaError, Unresolvable, RecursionError) as exc:
                raise ValueError("Invalid or unresolved response schema") from exc
        return data

    def _object(self, value: Any) -> dict[str, Any]:
        """Return object for ILLMUtility.

        Args:
            value (Any): Value to process.

        Returns:
            dict[str, Any]: Value returned to the caller.

        Raises:
            LLMException: Self.provider returned an invalid object.
        """
        if not isinstance(value, dict):
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned an invalid object")
        return value

    def _objects(self, value: Any) -> list[dict[str, Any]]:
        """Return objects for ILLMUtility.

        Args:
            value (Any): Value to process.

        Returns:
            list[dict[str, Any]]: Value returned to the caller.

        Raises:
            LLMException: Self.provider returned an invalid list.
        """
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned an invalid list")
        return value

    def _text_part(self, value: Any) -> str:
        """Return text part for ILLMUtility.

        Args:
            value (Any): Value to process.

        Returns:
            str: Value returned to the caller.

        Raises:
            LLMException: Self.provider returned a non-text message.
        """
        if not isinstance(value, str):
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned a non-text message")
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
        """Return response for ILLMUtility.

        Args:
            text (str): Text.
            model (str): Model type used to represent stored records.
            input_tokens (int | None): Input tokens.
            output_tokens (int | None): Output tokens.
            json_output (bool): Json output.
            schema (dict[str, Any] | None): Expected structure of the data.

        Returns:
            LLMResponse: Response result for ILLMUtility.

        Raises:
            LLMException: Self.provider returned no text. Self.provider returned an invalid model. Self.provider returned invalid token usage.
        """
        if not self._text_part(text).strip():
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned no text")
        if not isinstance(model, str) or not model.strip():
            raise ExceptionDependency.create(LLMException, f"{self.provider} returned an invalid model")
        for count in (input_tokens, output_tokens):
            if count is not None and (type(count) is not int or count < 0):
                raise ExceptionDependency.create(
                    LLMException, f"{self.provider} returned invalid token usage"
                )
        data = self.parse_json(text, schema) if json_output or schema is not None else None
        return LLMResponse(text, self.provider, model, input_tokens, output_tokens, data)

    @staticmethod
    def json_instruction(system: str | None, schema: dict[str, Any] | None) -> str:
        """Return json instruction for ILLMUtility.

        Args:
            system (str | None): System.
            schema (dict[str, Any] | None): Expected structure of the data.

        Returns:
            str: Json instruction result for ILLMUtility.

        Raises:
            None.
        """
        instruction = "Respond with one valid JSON object only, without markdown or explanations."
        if schema:
            instruction += f" It must match this JSON schema: {json.dumps(schema)}"
        return f"{system}\n\n{instruction}" if system else instruction

    async def _post(self, url: str, headers: dict[str, str], body: dict[str, Any]) -> dict[str, Any]:
        """Return post for ILLMUtility.

        Args:
            url (str): Destination or resource address.
            headers (dict[str, str]): Header values for the exchange.
            body (dict[str, Any]): Payload supplied by the caller.

        Returns:
            dict[str, Any]: Data returned to the caller.

        Raises:
            LLMException: Self.provider returned an error. Self.provider returned HTTP response.status code. Self.provider request failed: type(exc). name.
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, transport=self.transport) as client:
                response = await client.post(url, json=body, headers=headers)
            response.raise_for_status()
            data = self._object(response.json())
            if data.get("error") is not None:
                raise ExceptionDependency.create(LLMException, f"{self.provider} returned an error")
            return data
        except httpx.HTTPStatusError as exc:
            self.logger.error(f"{self.provider} returned HTTP {response.status_code}")
            raise ExceptionDependency.create(
                LLMException, f"{self.provider} returned HTTP {response.status_code}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise ExceptionDependency.create(
                LLMException, f"{self.provider} request failed: {type(exc).__name__}"
            ) from exc

    def _require(self, value: str | None, *names: str) -> str:
        """Require ILLM utility.

        Args:
            value (str | None): Value to process.
            names (str): Names.

        Returns:
            str: Value returned to the caller.

        Raises:
            RuntimeError: Set ' or '.join(names) to use self.provider.
        """
        value = value or first_env(*names)
        if not value:
            raise RuntimeError(f"Set {' or '.join(names)} to use {self.provider}")
        return value

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
