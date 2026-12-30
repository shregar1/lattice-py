from typing import Self

from dtos.middleware.request_context.abstraction import RequestContext
from utilities.log_identity import log_identity


class PreRequestContext(RequestContext):
    @classmethod
    def from_verified(cls, urn: str, reference: str, device: str, idempotency_key: str | None = None) -> Self:
        return cls(
            request_id=urn,
            urn=urn,
            reference_id=reference,
            reference_urn=reference,
            device_fingerprint=log_identity("device_fingerprint", device),
            idempotency_key=log_identity("idempotency_key", idempotency_key) if idempotency_key else None,
        )
