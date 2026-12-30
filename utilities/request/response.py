"""Provide response request utilities operations.

Import error_response, handle_http_error, handle_validation_error from utilities.request.response.

Class:
    None.

Method:
    error_response(status_code, key, message, headers=None, urn=None, reference_urn=None, errors=None) (JSONResponse): Return error response.
    handle_http_error(request, exc) (JSONResponse): Handle http error.
    handle_validation_error(request, exc) (JSONResponse): Handle validation error.
    handle_exception(request, exc) (JSONResponse): Handle exception.
    handle_database_error(request, exc) (JSONResponse): Handle database error.

Var:
    None.

Example:
    >>> from utilities.request.response import error_response
    >>> from inspect import signature
    >>> 'status_code' in signature(error_response).parameters
    True
"""

from datetime import UTC, datetime
from http import HTTPStatus
from typing import Any

from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import DBAPIError
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from abstractions.exception import ExceptionLayer
from dependencies.dto import dto_type
from dtos.response.envelope import Envelope
from exceptions.app import ApplicationError
from exceptions.http.column_value import ColumnValueException
from exceptions.http.still_in_use import StillInUseException
from factories.exception import ExceptionFactory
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
    """Return error response.

    Args:
        status_code (int): HTTP status sent to the caller.
        key (str): Lookup key for the requested entry.
        message (str): Message associated with the operation.
        headers (dict[str, str] | None): Header values for the exchange.
        urn (str | None): Stable resource or transaction identifier.
        reference_urn (str | None): Correlation value supplied by the caller.
        errors (list[dict[str, Any]] | None): Validation or processing failures reported to the caller.

    Returns:
        JSONResponse: Error response result.

    Raises:
        None.
    """
    body = dto_type(Envelope)(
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
    """Handle http error.

    Args:
        request (Request): Incoming request and its scoped state.
        exc (HTTPException): Exception being handled.

    Returns:
        JSONResponse: Handle http error result.

    Raises:
        None.
    """
    try:
        status = HTTPStatus(exc.status_code)
    except ValueError:
        return error_response(exc.status_code, "HTTP_ERROR", "Request failed", headers=exc.headers)
    return error_response(exc.status_code, status.name, status.phrase, headers=exc.headers)


async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle validation error.

    Args:
        request (Request): Incoming request and its scoped state.
        exc (RequestValidationError): Exception being handled.

    Returns:
        JSONResponse: Handle validation error result.

    Raises:
        None.
    """
    errors = [{"field": ".".join(map(str, item["loc"])), "reason": item["msg"]} for item in exc.errors()]
    return error_response(422, "VALIDATION_ERROR", "Validation error", errors=errors)


async def handle_exception(request: Request, exc: ExceptionLayer) -> JSONResponse:
    """Handle exception.

    Args:
        request (Request): Incoming request and its scoped state.
        exc (ExceptionLayer): Exception being handled.

    Returns:
        JSONResponse: Handle exception result.

    Raises:
        None.
    """
    if isinstance(exc, ApplicationError):
        exc = ExceptionFactory().translate(exc)
    return error_response(exc.status_code, exc.key, exc.message)


async def handle_database_error(request: Request, exc: DBAPIError) -> JSONResponse:
    """Handle database error.

    Args:
        request (Request): Incoming request and its scoped state.
        exc (DBAPIError): Exception being handled.

    Returns:
        JSONResponse: Handle database error result.

    Raises:
        None.
    """
    refused = ColumnValueException.of_database(exc) or StillInUseException.of_database(exc)
    if refused is None:
        raise exc
    return await handle_exception(request, refused)
