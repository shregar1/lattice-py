"""Record private reads before any part of the response reaches the caller.

Import StaffAccessLogMiddleware from middlewares.logging.staff_access_log. Install the middleware through the application middleware factory.

Class:
    StaffAccessLogMiddleware: Record private reads before any part of the response reaches the caller.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.logging.staff_access_log import StaffAccessLogMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(StaffAccessLogMiddleware).parameters
    True
"""

from collections.abc import Sequence
from uuid import UUID

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.lookup.user_type import UserType
from dtos.middleware.api import APIDTO
from middlewares.logging.abstraction import ILoggingMiddleware
from services.staff_access import StaffAccessService
from utilities.metrics import increment


class StaffAccessLogMiddleware(ILoggingMiddleware):
    """Record private reads before any part of the response reaches the caller.

    Attributes:
        service (StaffAccessService): Service responsible for the underlying business operation.
        app (ASGIApp): Application that owns the request lifecycle.
        private (dict): Private.

    Methods:
        None.

    Example:
        >>> from middlewares.logging.staff_access_log import StaffAccessLogMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(StaffAccessLogMiddleware).parameters
        True
    """

    def __init__(self, app: ASGIApp, apis: Sequence[APIDTO], service: StaffAccessService) -> None:
        """Initialize StaffAccessLogMiddleware with app, apis, service.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            apis (Sequence[APIDTO]): Apis.
            service (StaffAccessService): Service responsible for the underlying business operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.service = service
        self.app = app
        self.private = {api.operation_id: api.private_data for api in apis if api.private_data}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply staff access log to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        state = scope.get("state", {})
        if scope["type"] != "http" or state.get("claims", {}).get("user_type_code") != UserType.ADMIN:
            await self.app(scope, receive, send)
            return

        async def audit(message: Message) -> None:
            """Audit staff access log.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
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
