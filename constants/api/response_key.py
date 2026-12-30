"""Define the supported values for API response key.

Import APIResponseKey from constants.api.response_key.

Class:
    APIResponseKey: Define the supported values for API response key.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.response_key import APIResponseKey
    >>> hasattr(APIResponseKey, "ENTITY_ACTION")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResponseKey(IAPIConstant):
    # What the API is about, what it does and an APIStatus: DOCUMENT_UPLOAD_SUCCESS, DOCUMENT_UPLOAD_FAILED.
    """Define the supported values for API response key.

    Attributes:
        ENTITY_ACTION (Final[str]): Named value for entity action.
        BAD_REQUEST (Final[str]): Named value for bad request.
        UNAUTHORIZED (Final[str]): Named value for unauthorized.
        FORBIDDEN (Final[str]): Named value for forbidden.
        NOT_FOUND (Final[str]): Named value for not found.
        METHOD_NOT_ALLOWED (Final[str]): Named value for method not allowed.
        CONFLICT (Final[str]): Named value for conflict.
        PAYLOAD_TOO_LARGE (Final[str]): Named value for payload too large.
        URI_TOO_LONG (Final[str]): Named value for uri too long.
        UNSUPPORTED_MEDIA_TYPE (Final[str]): Named value for unsupported media type.
        UNPROCESSABLE_ENTITY (Final[str]): Named value for unprocessable entity.
        TOO_MANY_REQUESTS (Final[str]): Named value for too many requests.
        REQUEST_HEADER_FIELDS_TOO_LARGE (Final[str]): Named value for request header fields too large.
        INTERNAL_SERVER_ERROR (Final[str]): Named value for internal server error.
        BAD_GATEWAY (Final[str]): Named value for bad gateway.
        SERVICE_UNAVAILABLE (Final[str]): Named value for service unavailable.
        GATEWAY_TIMEOUT (Final[str]): Named value for gateway timeout.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.response_key import APIResponseKey
        >>> hasattr(APIResponseKey, "ENTITY_ACTION")
        True
    """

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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "APIResponseKey"
