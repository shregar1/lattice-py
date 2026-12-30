from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from exceptions.http.abstraction import IHTTPException


class HTTPException(IHTTPException):
    key: str = ExceptionKey.INTERNAL_SERVER_ERROR
    http_status: int = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, message: str) -> None:
        super().__init__(message, key=self.key, code=self.key, status_code=self.http_status)

    @property
    def entity(self) -> str:
        return type(self).__name__


class BadInputException(HTTPException):
    key = ExceptionKey.BAD_INPUT
    http_status = HTTPStatus.BAD_REQUEST


class UnauthorizedException(HTTPException):
    key = ExceptionKey.UNAUTHORIZED
    http_status = HTTPStatus.UNAUTHORIZED


class ForbiddenException(HTTPException):
    key = ExceptionKey.FORBIDDEN
    http_status = HTTPStatus.FORBIDDEN


class NotFoundException(HTTPException):
    key = ExceptionKey.NOT_FOUND
    http_status = HTTPStatus.NOT_FOUND


class ConflictException(HTTPException):
    key = ExceptionKey.CONFLICT
    http_status = HTTPStatus.CONFLICT


class PayloadTooLargeException(HTTPException):
    key = ExceptionKey.PAYLOAD_TOO_LARGE
    http_status = HTTPStatus.PAYLOAD_TOO_LARGE


class UnprocessableEntityException(HTTPException):
    key = ExceptionKey.UNPROCESSABLE_ENTITY
    http_status = HTTPStatus.UNPROCESSABLE_ENTITY


class TooManyRequestsException(HTTPException):
    key = ExceptionKey.TOO_MANY_REQUESTS
    http_status = HTTPStatus.TOO_MANY_REQUESTS


class ServiceUnavailableException(HTTPException):
    key = ExceptionKey.SERVICE_UNAVAILABLE
    http_status = HTTPStatus.SERVICE_UNAVAILABLE


class BadGatewayException(HTTPException):
    key = ExceptionKey.BAD_GATEWAY
    http_status = HTTPStatus.BAD_GATEWAY
