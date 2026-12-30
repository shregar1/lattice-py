"""Describe the fields carried by Envelope.

Import Envelope, T from dtos.response.envelope.

Class:
    Envelope: Describe the fields carried by Envelope.

Method:
    None.

Var:
    T (TypeVar): Named value for t.

Example:
    >>> from dtos.response.envelope import Envelope
    >>> 'transaction_urn' in Envelope.model_fields
    True
"""

from datetime import datetime
from typing import Any, Generic, Literal, TypeVar

from pydantic import Field

from dtos.response.abstraction import IResponseDTO

T = TypeVar("T")


class Envelope(IResponseDTO, Generic[T]):
    """Describe the fields carried by Envelope.

    Attributes:
        transaction_urn (str): Correlation identifier assigned to this exchange.
        reference_urn (str | None): Correlation value supplied by the caller.
        status (Literal['SUCCESS', 'FAILED']): Outcome or current state of the operation.
        response_message (str): Human-readable result of the operation.
        response_key (str): Stable result code for API clients.
        data (T): Input data for this operation.
        errors (list[dict[str, Any]]): Validation or processing failures reported to the caller.
        timestamp (datetime): Time at which the event was recorded.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.response.envelope import Envelope
        >>> 'transaction_urn' in Envelope.model_fields
        True
    """

    transaction_urn: str = Field(alias="transactionUrn")
    reference_urn: str | None = Field(alias="referenceUrn")
    status: Literal["SUCCESS", "FAILED"]
    response_message: str = Field(alias="responseMessage")
    response_key: str = Field(alias="responseKey")
    data: T
    errors: list[dict[str, Any]]
    timestamp: datetime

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
        return "Envelope"
