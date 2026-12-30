"""Describe the fields carried by PreRequestContext.

Import PreRequestContext from dtos.middleware.request_context.pre.

Class:
    PreRequestContext: Describe the fields carried by PreRequestContext.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.request_context.pre import PreRequestContext
    >>> from inspect import signature
    >>> 'urn' in signature(PreRequestContext.from_verified).parameters
    True
"""

from typing import Self

from dtos.middleware.request_context.abstraction import RequestContext
from utilities.log_identity import log_identity


class PreRequestContext(RequestContext):
    """Describe the fields carried by PreRequestContext.

    Attributes:
        None.

    Methods:
        from_verified(urn, reference, device, idempotency_key=None) (Self): Construct the result from verified.

    Example:
        >>> from dtos.middleware.request_context.pre import PreRequestContext
        >>> from inspect import signature
        >>> 'urn' in signature(PreRequestContext.from_verified).parameters
        True
    """

    @classmethod
    def from_verified(cls, urn: str, reference: str, device: str, idempotency_key: str | None = None) -> Self:
        """Construct the result from verified.

        Args:
            urn (str): Stable resource or transaction identifier.
            reference (str): Reference.
            device (str): Device.
            idempotency_key (str | None): Key used to recognize a retried operation.

        Returns:
            Self: From verified result for PreRequestContext.

        Raises:
            None.
        """
        return cls(
            request_id=urn,
            urn=urn,
            reference_id=reference,
            reference_urn=reference,
            device_fingerprint=log_identity("device_fingerprint", device),
            idempotency_key=log_identity("idempotency_key", idempotency_key) if idempotency_key else None,
        )
