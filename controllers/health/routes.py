import asyncio
from time import time

from fastapi import APIRouter, Request
from starlette.responses import JSONResponse

from startup import logger
from utilities.metrics import increment
from utilities.request.response import error_response

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", responses={503: {"description": "Dependencies unavailable"}})
async def ready(request: Request) -> JSONResponse:
    state = request.app.state
    try:
        async with asyncio.timeout(3):
            available = state.blacklist.ready and await state.storage.ready()
            if available:
                available = await state.logs.ready()
            if available and state.scanner is not None:
                available = await state.scanner.ready()
            if available and state.records is not state.storage:
                available = await state.records.ready()
    except Exception as exc:  # noqa: BLE001 - any failed dependency check means unready
        logger.warning(f"Readiness check failed ({type(exc).__name__})")
        available = False
    # Only completed checks move the heartbeat. A cancelled or stalled probe
    # should become visible even if /metrics still answers.
    state.last_readiness_check = int(time())
    if not available:
        increment("readiness_failures")
        return error_response(503, "SERVICE_UNAVAILABLE", "Dependencies unavailable")
    return JSONResponse({"status": "ready"})
