from abc import ABC
from typing import Any

from startup import logger


class ILayer(ABC):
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
        from utilities.request.context import get_request_context

        return get_request_context("request_context")

    @property
    def reference_id(self) -> str | None:
        from utilities.request.context import get_request_context

        return get_request_context("reference_id")

    @property
    def reference_urn(self) -> str | None:
        return self.reference_id

    @property
    def idempotency_key(self) -> str | None:
        from utilities.request.context import get_request_context

        return get_request_context("idempotency_key")

    @property
    def device_fingerprint(self) -> str | None:
        from utilities.request.context import get_request_context

        return get_request_context("device_fingerprint")

    def _log_default(self, field: str) -> Any:
        return getattr(self, field, None)

    @property
    def logger(self) -> Any:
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
        return type(self).__name__

    @property
    def entity(self) -> str:
        return type(self).__name__
