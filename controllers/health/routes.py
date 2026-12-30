"""Provide routes health controllers operations.

Import health, ready, router from controllers.health.routes. Register the controller with the API router during application setup.

Class:
    None.

Method:
    health() (dict[str, str]): Report that the HTTP process is running.
    ready(request) (JSONResponse): Check required dependencies and record the last completed readiness probe.

Var:
    router (APIRouter): Router that receives endpoint registrations.

Example:
    >>> from controllers.health.routes import health
    >>> callable(health)
    True
"""

from time import time

from fastapi import APIRouter, Request
from starlette.responses import JSONResponse

from utilities.metrics import increment
from utilities.request.response import error_response

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    """Report that the HTTP process is running.

    Args:
        None.

    Returns:
        dict[str, str]: Health result.

    Raises:
        None.
    """
    return {"status": "ok"}


@router.get("/ready", responses={503: {"description": "Dependencies unavailable"}})
async def ready(request: Request) -> JSONResponse:
    """Check required dependencies and record the last completed readiness probe.

    Args:
        request (Request): Incoming request and its scoped state.

    Returns:
        JSONResponse: Ready result.

    Raises:
        None.
    """
    state = request.app.state
    available = await state.readiness.execute()
    # Only completed checks move the heartbeat. A cancelled or stalled probe
    # should become visible even if /metrics still answers.
    state.last_readiness_check = int(time())
    if not available:
        increment("readiness_failures")
        return error_response(503, "SERVICE_UNAVAILABLE", "Dependencies unavailable")
    return JSONResponse({"status": "ready"})
