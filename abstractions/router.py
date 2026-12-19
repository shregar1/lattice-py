from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any

from fastapi import APIRouter, Response, params
from fastapi.utils import is_body_allowed_for_status_code

if TYPE_CHECKING:
    from dtos.middleware import APIDTO

API_ATTRIBUTE = "__api__"


def api(definition: "APIDTO", *, dependencies: Sequence[params.Depends] = ()) -> Callable:
    def decorator(handle: Callable) -> Callable:
        setattr(handle, API_ATTRIBUTE, (definition, tuple(dependencies)))
        return handle

    return decorator


def add_api(
    router: APIRouter,
    endpoint: Callable,
    name: str,
    definition: "APIDTO",
    dependencies: Sequence[params.Depends],
) -> None:
    path = definition.path.removeprefix(router.prefix)
    if definition.method == "WEBSOCKET":
        router.add_api_websocket_route(path, endpoint, name, dependencies=dependencies)
        return
    router.add_api_route(
        path,
        endpoint,
        name=name,
        methods=[definition.method],
        summary=definition.summary,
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
