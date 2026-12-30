"""Provide router abstractions operations.

Import add_api, with_status, API_ATTRIBUTE from abstractions.router.

Class:
    None.

Method:
    add_api(router, endpoint, name, definition, dependencies) (None): Add api.
    with_status(response, status_code) (Any): Return with status.

Var:
    API_ATTRIBUTE (str): Named value for api attribute.

Example:
    >>> from abstractions.router import add_api
    >>> from inspect import signature
    >>> 'router' in signature(add_api).parameters
    True
"""

from collections.abc import Callable, Sequence
from typing import Any, TYPE_CHECKING

from fastapi import APIRouter, Depends, Response, params
from fastapi.security import HTTPBearer
from fastapi.utils import is_body_allowed_for_status_code
from starlette.requests import HTTPConnection

if TYPE_CHECKING:
    from dtos.middleware import APIDTO

API_ATTRIBUTE = "__api__"


def add_api(
    router: APIRouter,
    endpoint: Callable,
    name: str,
    definition: "APIDTO",
    dependencies: Sequence[params.Depends],
) -> None:
    """Add api.

    Args:
        router (APIRouter): Router that receives endpoint registrations.
        endpoint (Callable): Endpoint.
        name (str): Name that identifies the requested item.
        definition ('APIDTO'): Definition.
        dependencies (Sequence[params.Depends]): Inputs required before this operation can run.

    Returns:
        None.

    Raises:
        None.
    """
    from constants.api.agent_action import AgentAction
    from dependencies.exception import ExceptionDependency
    from exceptions.http.errors import ForbiddenException, UnauthorizedException

    async def require_role(connection: HTTPConnection) -> None:
        """Require role.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            None.

        Raises:
            UnauthorizedException: Sign in to continue.
            ForbiddenException: Access forbidden.
        """
        claims = getattr(connection.state, "claims", None)
        if not claims:
            raise ExceptionDependency.create(UnauthorizedException, "Sign in to continue")
        if claims.get("user_type_code") not in definition.user_types:
            raise ExceptionDependency.create(ForbiddenException, "Access forbidden")

    if definition.agent_access.action != AgentAction.LOGIN:
        dependencies = [Depends(require_role), *dependencies]
        if definition.method != "WEBSOCKET":
            dependencies.append(Depends(HTTPBearer(auto_error=False)))

    path = definition.url.removeprefix(router.prefix)
    if definition.method == "WEBSOCKET":
        router.add_api_websocket_route(path, endpoint, name, dependencies=dependencies)
        return
    router.add_api_route(
        path,
        endpoint,
        name=name,
        methods=[definition.method],
        summary=definition.summary,
        description=definition.description.text(definition.user_types),
        tags=list(definition.tags),
        response_model=definition.response_model,
        status_code=definition.status_code,
        deprecated=definition.deprecated,
        responses=definition.responses,
        response_class=definition.response_class,
        operation_id=definition.operation_id,
        openapi_extra=definition.openapi_extra,
        dependencies=dependencies,
    )


def with_status(response: Any, status_code: int) -> Any:
    # FastAPI sets the status only when the controller returns plain data.
    # An error or a redirect keeps its own status.
    """Return with status.

    Args:
        response (Any): Response sent to the caller.
        status_code (int): HTTP status sent to the caller.

    Returns:
        Any: With status result.

    Raises:
        None.
    """
    if not isinstance(response, Response) or not 200 <= response.status_code < 300:
        return response
    if is_body_allowed_for_status_code(status_code):
        response.status_code = status_code
        return response
    empty = Response(status_code=status_code, background=response.background)
    empty.raw_headers = [
        (name, value)
        for name, value in response.raw_headers
        if name not in (b"content-length", b"content-type")
    ]
    return empty
