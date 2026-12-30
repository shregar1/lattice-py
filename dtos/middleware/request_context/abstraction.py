"""Define the common interface for dtos.middleware.request_context.

Extend RequestContext when adding implementations to dtos.middleware.request_context.

Class:
    RequestContext: Safe correlation fields. Credentials and raw retry keys stay outside this DTO.

Method:
    None.

Var:
    Masked (Any): Masked.

Example:
    >>> from dtos.middleware.request_context.abstraction import RequestContext
    >>> callable(RequestContext.matching_identifiers)
    True
"""

from typing import Annotated, Self
from uuid import UUID

from pydantic import ConfigDict, Field, model_validator

from constants.request_headers import REFERENCE_PATTERN
from dtos.middleware.abstraction import IMiddlewareDTO

Masked = Annotated[str, Field(pattern=r"^hmac-[0-9a-f]{32}$")]


class RequestContext(IMiddlewareDTO):
    """Safe correlation fields. Credentials and raw retry keys stay outside this DTO.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        request_id (str): Internal identifier for the current request.
        urn (str): Stable resource or transaction identifier.
        reference_id (str): Caller-supplied request reference.
        reference_urn (str): Correlation value supplied by the caller.
        idempotency_key (Masked | None): Key used to recognize a retried operation.
        device_fingerprint (Masked): Device identity associated with the request.
        entity (str): Name used to identify the component within its layer.

    Methods:
        matching_identifiers() (Self): Require the transaction and reference aliases to agree.

    Example:
        >>> from dtos.middleware.request_context.abstraction import RequestContext
        >>> callable(RequestContext.matching_identifiers)
        True
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, hide_input_in_errors=True)

    request_id: str
    urn: str
    reference_id: str = Field(pattern=REFERENCE_PATTERN)
    reference_urn: str
    idempotency_key: Masked | None = None
    device_fingerprint: Masked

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

    @model_validator(mode="after")
    def matching_identifiers(self) -> Self:
        """Require the transaction and reference aliases to agree.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            ValueError: Invalid request identifiers. Invalid reference identifiers.
        """
        identifier = UUID(self.request_id)
        if self.request_id not in (identifier.hex, str(identifier)) or self.urn != self.request_id:
            raise ValueError("Invalid request identifiers")
        if self.reference_id != self.reference_urn:
            raise ValueError("Invalid reference identifiers")
        return self
