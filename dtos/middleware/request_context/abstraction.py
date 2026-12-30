from typing import Annotated, Self
from uuid import UUID

from pydantic import ConfigDict, Field, model_validator

from constants.request_headers import REFERENCE_PATTERN
from dtos.middleware.abstraction import IMiddlewareDTO

Masked = Annotated[str, Field(pattern=r"^hmac-[0-9a-f]{32}$")]


class RequestContext(IMiddlewareDTO):
    """Safe correlation fields. Credentials and raw retry keys stay outside this DTO."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, hide_input_in_errors=True)

    request_id: str
    urn: str
    reference_id: str = Field(pattern=REFERENCE_PATTERN)
    reference_urn: str
    idempotency_key: Masked | None = None
    device_fingerprint: Masked

    @property
    def entity(self) -> str:
        return type(self).__name__

    @model_validator(mode="after")
    def matching_identifiers(self) -> Self:
        identifier = UUID(self.request_id)
        if self.request_id not in (identifier.hex, str(identifier)) or self.urn != self.request_id:
            raise ValueError("Invalid request identifiers")
        if self.reference_id != self.reference_urn:
            raise ValueError("Invalid reference identifiers")
        return self
