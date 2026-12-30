"""Represent model data exchanged between layers.

Import ModelDTO from dtos.service.llm.model.

Class:
    ModelDTO: Represent model data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.model import ModelDTO
    >>> 'model_provider' in ModelDTO.model_fields
    True
"""

from typing import Annotated

from pydantic import ConfigDict

from constants.llm import LLMProvider, ModelProvider, ModelType
from dtos.middleware.field import one_of
from dtos.service.llm.abstraction import ILLMServiceDTO
from utilities.pydantic import StringField


class ModelDTO(ILLMServiceDTO):
    """Represent model data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        model_provider (Annotated[str, one_of(ModelProvider)]): Who made the model.
        code (str): Name to send to the client. It differs from one client to another.
        client_provider (Annotated[str, one_of(LLMProvider)]): Client that serves it, as LLMFactory knows it.
        model_type (Annotated[str, one_of(ModelType)]): What the model does.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.model import ModelDTO
        >>> 'model_provider' in ModelDTO.model_fields
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "A model, and the client that reaches it."},
    )

    model_provider: Annotated[str, one_of(ModelProvider)] = StringField(
        description="Who made the model", examples=["anthropic"]
    )
    code: str = StringField(
        description="Name to send to the client. It differs from one client to another.",
        examples=["anthropic/claude-opus-5.5"],
        allow_empty=False,
        max_length=255,
    )
    client_provider: Annotated[str, one_of(LLMProvider)] = StringField(
        description="Client that serves it, as LLMFactory knows it", examples=["openrouter"]
    )
    model_type: Annotated[str, one_of(ModelType)] = StringField(
        description="What the model does", examples=["text"]
    )
