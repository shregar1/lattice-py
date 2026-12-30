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

    @property
    def logger(self) -> Any:
        from utilities.log_identity import log_identity
        from utilities.request.context import get_request_context

        context = self.request_context
        return logger.bind(
            channel=type(self).__module__,
            urn=get_request_context("urn", self.urn),
            reference_id=self.reference_id,
            reference_urn=self.reference_urn,
            idempotency_key=context.idempotency_key
            if context
            else log_identity("idempotency_key", self.idempotency_key),
            device_fingerprint=context.device_fingerprint
            if context
            else log_identity("device_fingerprint", self.device_fingerprint),
            user_id=get_request_context("user_id", self.user_id),
            user_urn=get_request_context("user_urn", self.user_urn),
            user_type_id=get_request_context("user_type_id"),
            tenant_id=self.tenant_id,
            tenant_urn=get_request_context("tenant_urn", self.tenant_urn),
            api_name=self.api_name,
            ip_address=self.ip_address,
            user_agent=self.user_agent,
        )

    @property
    def name(self) -> str:
        return type(self).__name__

    @property
    def entity(self) -> str:
        return type(self).__name__
