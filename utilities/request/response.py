from datetime import UTC, datetime
from http import HTTPStatus
from typing import Any

from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import DBAPIError
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from abstractions.exception import ExceptionLayer
from dtos.response.envelope import Envelope
from exceptions.http.column_value import ColumnValueException
from exceptions.http.still_in_use import StillInUseException
from utilities.request.context import get_request_context


def error_response(
    status_code: int,
    key: str,
    message: str,
    headers: dict[str, str] | None = None,
    urn: str | None = None,
    reference_urn: str | None = None,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    body = Envelope(
        transaction_urn=urn or get_request_context("urn", ""),
        reference_urn=reference_urn or get_request_context("reference_urn"),
        status="FAILED",
        response_message=message,
        response_key=key,
        data={},
        errors=errors or [],
        timestamp=datetime.now(UTC),
    )
    return JSONResponse(body.model_dump(mode="json", by_alias=True), status_code=status_code, headers=headers)


async def handle_http_error(request: Request, exc: HTTPException) -> JSONResponse:
    try:
        status = HTTPStatus(exc.status_code)
    except ValueError:
        return error_response(exc.status_code, "HTTP_ERROR", "Request failed", headers=exc.headers)
    return error_response(exc.status_code, status.name, status.phrase, headers=exc.headers)


async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [{"field": ".".join(map(str, item["loc"])), "reason": item["msg"]} for item in exc.errors()]
    return error_response(422, "VALIDATION_ERROR", "Validation error", errors=errors)


async def handle_exception(request: Request, exc: ExceptionLayer) -> JSONResponse:
    return error_response(exc.status_code, exc.key, exc.message)


async def handle_database_error(request: Request, exc: DBAPIError) -> JSONResponse:
    refused = ColumnValueException.of_database(exc) or StillInUseException.of_database(exc)
    if refused is None:
        raise exc
    return await handle_exception(request, refused)
