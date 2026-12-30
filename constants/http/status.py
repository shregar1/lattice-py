"""Define the supported values for HTTP status.

Import HTTPStatus from constants.http.status.

Class:
    HTTPStatus: Define the supported values for HTTP status.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.http.status import HTTPStatus
    >>> hasattr(HTTPStatus, "SWITCHING_PROTOCOLS")
    True
"""

from typing import Final

from constants.http.abstraction import IHTTPConstant


class HTTPStatus(IHTTPConstant):
    """Define the supported values for HTTP status.

    Attributes:
        SWITCHING_PROTOCOLS (Final[int]): Named value for switching protocols.
        OK (Final[int]): Named value for ok.
        CREATED (Final[int]): Named value for created.
        ACCEPTED (Final[int]): Named value for accepted.
        NO_CONTENT (Final[int]): Named value for no content.
        PARTIAL_CONTENT (Final[int]): Named value for partial content.
        NOT_MODIFIED (Final[int]): Named value for not modified.
        MOVED_PERMANENTLY (Final[int]): Named value for moved permanently.
        FOUND (Final[int]): Named value for found.
        SEE_OTHER (Final[int]): Named value for see other.
        TEMPORARY_REDIRECT (Final[int]): Named value for temporary redirect.
        PERMANENT_REDIRECT (Final[int]): Named value for permanent redirect.
        BAD_REQUEST (Final[int]): Named value for bad request.
        UNAUTHORIZED (Final[int]): Named value for unauthorized.
        FORBIDDEN (Final[int]): Named value for forbidden.
        NOT_FOUND (Final[int]): Named value for not found.
        METHOD_NOT_ALLOWED (Final[int]): Named value for method not allowed.
        CONFLICT (Final[int]): Named value for conflict.
        PAYLOAD_TOO_LARGE (Final[int]): Named value for payload too large.
        URI_TOO_LONG (Final[int]): Named value for uri too long.
        UNSUPPORTED_MEDIA_TYPE (Final[int]): Named value for unsupported media type.
        UNPROCESSABLE_ENTITY (Final[int]): Named value for unprocessable entity.
        TOO_MANY_REQUESTS (Final[int]): Named value for too many requests.
        REQUEST_HEADER_FIELDS_TOO_LARGE (Final[int]): Named value for request header fields too large.
        INTERNAL_SERVER_ERROR (Final[int]): Named value for internal server error.
        BAD_GATEWAY (Final[int]): Named value for bad gateway.
        SERVICE_UNAVAILABLE (Final[int]): Named value for service unavailable.
        GATEWAY_TIMEOUT (Final[int]): Named value for gateway timeout.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.http.status import HTTPStatus
        >>> hasattr(HTTPStatus, "SWITCHING_PROTOCOLS")
        True
    """

    SWITCHING_PROTOCOLS: Final[int] = 101
    OK: Final[int] = 200
    CREATED: Final[int] = 201
    ACCEPTED: Final[int] = 202
    NO_CONTENT: Final[int] = 204
    PARTIAL_CONTENT: Final[int] = 206
    NOT_MODIFIED: Final[int] = 304
    MOVED_PERMANENTLY: Final[int] = 301
    FOUND: Final[int] = 302
    SEE_OTHER: Final[int] = 303
    TEMPORARY_REDIRECT: Final[int] = 307
    PERMANENT_REDIRECT: Final[int] = 308
    BAD_REQUEST: Final[int] = 400
    UNAUTHORIZED: Final[int] = 401
    FORBIDDEN: Final[int] = 403
    NOT_FOUND: Final[int] = 404
    METHOD_NOT_ALLOWED: Final[int] = 405
    CONFLICT: Final[int] = 409
    PAYLOAD_TOO_LARGE: Final[int] = 413
    URI_TOO_LONG: Final[int] = 414
    UNSUPPORTED_MEDIA_TYPE: Final[int] = 415
    UNPROCESSABLE_ENTITY: Final[int] = 422
    TOO_MANY_REQUESTS: Final[int] = 429
    REQUEST_HEADER_FIELDS_TOO_LARGE: Final[int] = 431
    INTERNAL_SERVER_ERROR: Final[int] = 500
    BAD_GATEWAY: Final[int] = 502
    SERVICE_UNAVAILABLE: Final[int] = 503
    GATEWAY_TIMEOUT: Final[int] = 504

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
        return "HTTPStatus"
