from typing import Final

from constants.http.abstraction import IHTTPConstant


class HTTPStatus(IHTTPConstant):
    SWITCHING_PROTOCOLS: Final[int] = 101
    OK: Final[int] = 200
    CREATED: Final[int] = 201
    ACCEPTED: Final[int] = 202
    NO_CONTENT: Final[int] = 204
    BAD_REQUEST: Final[int] = 400
    UNAUTHORIZED: Final[int] = 401
    FORBIDDEN: Final[int] = 403
    NOT_FOUND: Final[int] = 404
    CONFLICT: Final[int] = 409
    PAYLOAD_TOO_LARGE: Final[int] = 413
    UNPROCESSABLE_ENTITY: Final[int] = 422
    TOO_MANY_REQUESTS: Final[int] = 429
    INTERNAL_SERVER_ERROR: Final[int] = 500
    SERVICE_UNAVAILABLE: Final[int] = 503

    @property
    def entity(self) -> str:
        return "HTTPStatus"
