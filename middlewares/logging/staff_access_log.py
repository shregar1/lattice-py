from collections.abc import Sequence
from uuid import UUID

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.lookup.user_type import UserType
from dtos.middleware.api import APIDTO
from middlewares.logging.abstraction import ILoggingMiddleware
from services.staff_access import StaffAccessService
from utilities.metrics import increment


class StaffAccessLogMiddleware(ILoggingMiddleware):
    """Record private reads before any part of the response reaches the caller."""

    def __init__(self, app: ASGIApp, apis: Sequence[APIDTO], service: StaffAccessService) -> None:
        self.service = service
        self.app = app
        self.private = {api.operation_id: api.private_data for api in apis if api.private_data}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        state = scope.get("state", {})
        if scope["type"] != "http" or state.get("claims", {}).get("user_type_code") != UserType.ADMIN:
            await self.app(scope, receive, send)
            return

        async def audit(message: Message) -> None:
            if message["type"] == "http.response.start" and 200 <= message["status"] < 300:
                operation = getattr(scope.get("route"), "operation_id", None)
                if operation in self.private:
                    event = {
                        "transaction_urn": state["urn"],
                        "api_name": operation,
                        "data_kind": self.private[operation],
                        "record_urn": str(UUID(str(scope["path_params"]["urn"]))),
                        "user_urn": state["user_urn"],
                        "tenant_urn": state.get("tenant_urn"),
                        "ip_address": state["ip_address"],
                    }
                    try:
                        await self.service.record(event)
                    except Exception:
                        increment("staff_access_log_failures")
                        raise
            await send(message)

        await self.app(scope, receive, audit)
