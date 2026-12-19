from datetime import UTC, datetime

from starlette.requests import Request
from starlette.responses import JSONResponse

from abstractions.exception import ExceptionLayer
from utilities.request.context import get_request_context


def error_response(
    status_code: int,
    key: str,
    message: str,
    headers: dict[str, str] | None = None,
    urn: str | None = None,
    reference_urn: str | None = None,
) -> JSONResponse:
    return JSONResponse(
        {
            "transactionUrn": urn or get_request_context("urn", ""),
            "referenceUrn": reference_urn or get_request_context("reference_urn"),
            "status": "FAILED",
            "responseMessage": message,
            "responseKey": key,
            "data": {},
            "errors": [],
            "timestamp": datetime.now(UTC).isoformat(),
        },
        status_code=status_code,
        headers=headers,
    )


async def handle_exception(request: Request, exc: ExceptionLayer) -> JSONResponse:
    return error_response(exc.status_code, exc.key, exc.message)
