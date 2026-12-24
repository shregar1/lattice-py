from datetime import UTC, datetime

from sqlalchemy.exc import DBAPIError
from starlette.requests import Request
from starlette.responses import JSONResponse

from abstractions.exception import ExceptionLayer
from constants.api.envelope import APIResponseField
from constants.api.status import APIStatus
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
) -> JSONResponse:
    return JSONResponse(
        {
            APIResponseField.TRANSACTION_URN: urn or get_request_context("urn", ""),
            APIResponseField.REFERENCE_URN: reference_urn or get_request_context("reference_urn"),
            APIResponseField.STATUS: APIStatus.FAILED,
            APIResponseField.RESPONSE_MESSAGE: message,
            APIResponseField.RESPONSE_KEY: key,
            APIResponseField.DATA: {},
            APIResponseField.ERRORS: [],
            APIResponseField.TIMESTAMP: datetime.now(UTC).isoformat(),
        },
        status_code=status_code,
        headers=headers,
    )


async def handle_exception(request: Request, exc: ExceptionLayer) -> JSONResponse:
    return error_response(exc.status_code, exc.key, exc.message)


async def handle_database_error(request: Request, exc: DBAPIError) -> JSONResponse:
    refused = ColumnValueException.of_database(exc) or StillInUseException.of_database(exc)
    if refused is None:
        raise exc
    return await handle_exception(request, refused)
