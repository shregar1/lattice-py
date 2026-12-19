from exceptions.http.abstraction import IHTTPException


class HTTPException(IHTTPException):
    key: str = "INTERNAL_SERVER_ERROR"
    http_status: int = 500

    def __init__(self, message: str) -> None:
        super().__init__(message, key=self.key, code=self.key, status_code=self.http_status)

    @property
    def entity(self) -> str:
        return type(self).__name__


class BadInputException(HTTPException):
    key = "BAD_INPUT"
    http_status = 400


class UnauthorizedException(HTTPException):
    key = "UNAUTHORIZED"
    http_status = 401


class ForbiddenException(HTTPException):
    key = "FORBIDDEN"
    http_status = 403


class NotFoundException(HTTPException):
    key = "NOT_FOUND"
    http_status = 404


class ConflictException(HTTPException):
    key = "CONFLICT"
    http_status = 409


class PayloadTooLargeException(HTTPException):
    key = "PAYLOAD_TOO_LARGE"
    http_status = 413


class UnprocessableEntityException(HTTPException):
    key = "UNPROCESSABLE_ENTITY"
    http_status = 422


class TooManyRequestsException(HTTPException):
    key = "TOO_MANY_REQUESTS"
    http_status = 429


class BadGatewayException(HTTPException):
    key = "BAD_GATEWAY"
    http_status = 502
