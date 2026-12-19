from typing import Any, Final

from constants.api.abstraction import IAPIConstant
from constants.http.status import HTTPStatus


class APIResponses(IAPIConstant):
    # What any API behind the login can answer with, besides success.
    ERRORS: Final[dict[int, dict[str, Any]]] = {
        HTTPStatus.BAD_REQUEST: {"description": "Invalid input"},
        HTTPStatus.UNAUTHORIZED: {"description": "Not logged in"},
        HTTPStatus.FORBIDDEN: {"description": "Not allowed for this user type"},
        HTTPStatus.PAYLOAD_TOO_LARGE: {"description": "Payload is too large"},
        HTTPStatus.TOO_MANY_REQUESTS: {"description": "Too many requests"},
        HTTPStatus.INTERNAL_SERVER_ERROR: {"description": "Internal server error"},
    }

    @property
    def entity(self) -> str:
        return "APIResponses"
