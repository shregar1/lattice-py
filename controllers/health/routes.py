from time import time

from fastapi import APIRouter, Request
from starlette.responses import JSONResponse

from utilities.metrics import increment
from utilities.request.response import error_response

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", responses={503: {"description": "Dependencies unavailable"}})
async def ready(request: Request) -> JSONResponse:
    state = request.app.state
    available = await state.readiness.execute()
    # Only completed checks move the heartbeat. A cancelled or stalled probe
    # should become visible even if /metrics still answers.
    state.last_readiness_check = int(time())
    if not available:
        increment("readiness_failures")
        return error_response(503, "SERVICE_UNAVAILABLE", "Dependencies unavailable")
    return JSONResponse({"status": "ready"})
