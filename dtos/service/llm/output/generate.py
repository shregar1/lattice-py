"""Represent generate text service output data exchanged between layers.

Import GenerateTextServiceOutputDTO from dtos.service.llm.output.generate.

Class:
    GenerateTextServiceOutputDTO: Represent generate text service output data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.output.generate import GenerateTextServiceOutputDTO
    >>> 'text' in GenerateTextServiceOutputDTO.model_fields
    True
"""

from typing import Any

from pydantic import ConfigDict

from dtos.service.llm.output.abstraction import IOutputLLMServiceDTO
from utilities.pydantic import CountField, JSONField, StringField, TextField


class GenerateTextServiceOutputDTO(IOutputLLMServiceDTO):
    """Represent generate text service output data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        text (str): Answer as the model wrote it.
        data (Any): Answer read as JSON, when JSON was asked for.
        provider (str): Provider that was asked.
        model (str): Model that answered.
        input_tokens (int | None): Tokens read, if the provider says.
        output_tokens (int | None): Tokens written, if the provider says.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.output.generate import GenerateTextServiceOutputDTO
        >>> 'text' in GenerateTextServiceOutputDTO.model_fields
        True
    """

    model_config = ConfigDict(json_schema_extra={"description": "What the language model answered."})

    text: str = TextField(description="Answer as the model wrote it")
    data: Any = JSONField(
        default=None, max_items=None, description="Answer read as JSON, when JSON was asked for"
    )
    provider: str = StringField(description="Provider that was asked", examples=["anthropic"])
    model: str = StringField(description="Model that answered", examples=["claude-opus-5-5"])
    input_tokens: int | None = CountField(
        default=None, description="Tokens read, if the provider says", examples=[120]
    )
    output_tokens: int | None = CountField(
        default=None, description="Tokens written, if the provider says", examples=[40]
    )
