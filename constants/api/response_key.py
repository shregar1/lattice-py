from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResponseKey(IAPIConstant):
    # What the API is about, what it does and an APIStatus: DOCUMENT_UPLOAD_SUCCESS, DOCUMENT_UPLOAD_FAILED.
    ENTITY_ACTION: Final[str] = "{entity}_{action_type}_{api_status}"

    # One for each HTTP error status.
    BAD_REQUEST: Final[str] = "BAD_REQUEST"
    UNAUTHORIZED: Final[str] = "UNAUTHORIZED"
    FORBIDDEN: Final[str] = "FORBIDDEN"
    NOT_FOUND: Final[str] = "NOT_FOUND"
    METHOD_NOT_ALLOWED: Final[str] = "METHOD_NOT_ALLOWED"
    CONFLICT: Final[str] = "CONFLICT"
    PAYLOAD_TOO_LARGE: Final[str] = "PAYLOAD_TOO_LARGE"
    URI_TOO_LONG: Final[str] = "URI_TOO_LONG"
    UNSUPPORTED_MEDIA_TYPE: Final[str] = "UNSUPPORTED_MEDIA_TYPE"
    UNPROCESSABLE_ENTITY: Final[str] = "UNPROCESSABLE_ENTITY"
    TOO_MANY_REQUESTS: Final[str] = "TOO_MANY_REQUESTS"
    REQUEST_HEADER_FIELDS_TOO_LARGE: Final[str] = "REQUEST_HEADER_FIELDS_TOO_LARGE"
    INTERNAL_SERVER_ERROR: Final[str] = "INTERNAL_SERVER_ERROR"
    BAD_GATEWAY: Final[str] = "BAD_GATEWAY"
    SERVICE_UNAVAILABLE: Final[str] = "SERVICE_UNAVAILABLE"
    GATEWAY_TIMEOUT: Final[str] = "GATEWAY_TIMEOUT"

    @property
    def entity(self) -> str:
        return "APIResponseKey"
