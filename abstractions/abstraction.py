"""Define the common interface for abstractions.

Extend ILayer when adding implementations to abstractions.

Class:
    ILayer: Define the shared layer contract.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.abstraction import ILayer
    >>> from inspect import signature
    >>> 'urn' in signature(ILayer).parameters
    True
"""

from abc import ABC
from typing import Any

from startup import logger


class ILayer(ABC):
    """Define the shared layer contract.

    Attributes:
        urn (str | None): Stable resource or transaction identifier.
        user_id (int | None): Internal account identifier.
        user_urn (str | None): Stable identifier of the authenticated user.
        tenant_id (int | None): Identifier for the tenant.
        tenant_urn (str | None): Tenant boundary for the operation.
        api_name (str | None): Name of the registered API operation.
        ip_address (str | None): Network address of the peer.
        user_agent (str | None): User agent reported by the client.
        request_context (Any): Request context bound to the current execution.
        reference_id (str | None): Caller-supplied request reference.
        reference_urn (str | None): Correlation value supplied by the caller.
        idempotency_key (str | None): Key used to recognize a retried operation.
        device_fingerprint (str | None): Device identity associated with the request.
        logger (Any): Logger for events emitted by this module.
        name (str): Name that identifies the requested item.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.abstraction import ILayer
        >>> from inspect import signature
        >>> 'urn' in signature(ILayer).parameters
        True
    """

    def __init__(
        self,
        urn: str | None = None,
        user_id: int | None = None,
        user_urn: str | None = None,
        tenant_id: int | None = None,
        tenant_urn: str | None = None,
        api_name: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize ILayer.

        Args:
            urn (str | None): Stable resource or transaction identifier.
            user_id (int | None): Internal account identifier.
            user_urn (str | None): Stable identifier of the authenticated user.
            tenant_id (int | None): Identifier for the tenant.
            tenant_urn (str | None): Tenant boundary for the operation.
            api_name (str | None): Name of the registered API operation.
            ip_address (str | None): Network address of the peer.
            user_agent (str | None): User agent reported by the client.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.urn = urn
        self.user_id = user_id
        self.user_urn = user_urn
        self.tenant_id = tenant_id
        self.tenant_urn = tenant_urn
        self.api_name = api_name
        self.ip_address = ip_address
        self.user_agent = user_agent

    @property
    def request_context(self):
        """Return the request context currently bound to this execution.

        Args:
            None.

        Returns:
            Any: Request context result for ILayer.

        Raises:
            None.
        """
        from utilities.request.context import get_request_context

        return get_request_context("request_context")

    @property
    def reference_id(self) -> str | None:
        """Read the reference supplied by the caller.

        Args:
            None.

        Returns:
            str | None: Reference id result for ILayer.

        Raises:
            None.
        """
        from utilities.request.context import get_request_context

        return get_request_context("reference_id")

    @property
    def reference_urn(self) -> str | None:
        """Read the reference URN for correlating downstream activity.

        Args:
            None.

        Returns:
            str | None: Reference id returned to the caller.

        Raises:
            None.
        """
        return self.reference_id

    @property
    def idempotency_key(self) -> str | None:
        """Read the optional key identifying retries of this operation.

        Args:
            None.

        Returns:
            str | None: Idempotency key result for ILayer.

        Raises:
            None.
        """
        from utilities.request.context import get_request_context

        return get_request_context("idempotency_key")

    @property
    def device_fingerprint(self) -> str | None:
        """Read the verified device identity for this request.

        Args:
            None.

        Returns:
            str | None: Device fingerprint result for ILayer.

        Raises:
            None.
        """
        from utilities.request.context import get_request_context

        return get_request_context("device_fingerprint")

    def _log_default(self, field: str) -> Any:
        """Log default.

        Args:
            field (str): Field.

        Returns:
            Any: Log default result for ILayer.

        Raises:
            None.
        """
        return getattr(self, field, None)

    @property
    def logger(self) -> Any:
        """Bind the current request and component to the logger.

        Args:
            None.

        Returns:
            Any: Logger result for ILayer.

        Raises:
            None.
        """
        from utilities.log_identity import log_identity
        from utilities.request.context import get_request_context

        context = self.request_context
        return logger.bind(
            channel=type(self).__module__,
            urn=get_request_context("urn", self._log_default("urn")),
            reference_urn=self.reference_urn,
            idempotency_key=context.idempotency_key
            if context
            else log_identity("idempotency_key", self.idempotency_key),
            device_fingerprint=context.device_fingerprint
            if context
            else log_identity("device_fingerprint", self.device_fingerprint),
            user_urn=get_request_context("user_urn", self._log_default("user_urn")),
            user_type_code=get_request_context("user_type_code"),
            tenant_urn=get_request_context("tenant_urn", self._log_default("tenant_urn")),
            api_name=self._log_default("api_name"),
            ip_address=self._log_default("ip_address"),
            user_agent=self._log_default("user_agent"),
        )

    @property
    def name(self) -> str:
        """Return name for ILayer.

        Args:
            None.

        Returns:
            str: Type(self) name returned to the caller.

        Raises:
            None.
        """
        return type(self).__name__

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
