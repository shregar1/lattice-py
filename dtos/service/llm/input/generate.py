"""Represent generate text service input data exchanged between layers.

Import GenerateTextServiceInputDTO from dtos.service.llm.input.generate.

Class:
    GenerateTextServiceInputDTO: Represent generate text service input data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.input.generate import GenerateTextServiceInputDTO
    >>> 'prompt' in GenerateTextServiceInputDTO.model_fields
    True
"""

from typing import Any

from pydantic import ConfigDict

from dtos.service.llm.input.abstraction import IInputLLMServiceDTO
from utilities.pydantic import BooleanField, CountField, DictField, StringField, TextField


class GenerateTextServiceInputDTO(IInputLLMServiceDTO):
    """Represent generate text service input data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        prompt (str): What to ask the model.
        system (str | None): How the model should behave.
        model (str | None): Model to ask, by its name at the provider. Left out, the configured one.
        json_output (bool): Whether the answer must be JSON. It is then in data as well.
        response_schema (dict[str, Any] | None): JSON schema of the answer. It asks for JSON by itself.
        max_tokens (int): Most tokens to write, thinking included.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.input.generate import GenerateTextServiceInputDTO
        >>> 'prompt' in GenerateTextServiceInputDTO.model_fields
        True
    """

    model_config = ConfigDict(
        json_schema_extra={"description": "What to ask a language model, and how it should answer."}
    )

    prompt: str = TextField(
        description="What to ask the model",
        examples=["Summarise this in one sentence."],
        allow_empty=False,
    )
    system: str | None = TextField(
        default=None,
        description="How the model should behave",
        examples=["You write short, plain answers."],
    )
    model: str | None = StringField(
        default=None,
        description="Model to ask, by its name at the provider. Left out, the configured one.",
        examples=["anthropic/claude-opus-5.5"],
        allow_empty=False,
        max_length=255,
    )
    json_output: bool = BooleanField(
        default=False, description="Whether the answer must be JSON. It is then in data as well."
    )
    response_schema: dict[str, Any] | None = DictField(
        max_items=None,
        default=None,
        description="JSON schema of the answer. It asks for JSON by itself.",
        examples=[{"type": "object", "properties": {"title": {"type": "string"}}}],
    )
    max_tokens: int = CountField(
        default=8192, description="Most tokens to write, thinking included", examples=[8192], ge=1
    )
