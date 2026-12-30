"""Define the supported values for CORS.

Import CORS from constants.cors.

Class:
    CORS: Define the supported values for CORS.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.cors import CORS
    >>> hasattr(CORS, "DEFAULT_ORIGINS")
    True
"""

from typing import Final

from constants.abstraction import IConstant
from constants.http import HTTPHeader, HTTPMethod


class CORS(IConstant):
    # Used while developing only.
    """Define the supported values for CORS.

    Attributes:
        DEFAULT_ORIGINS (Final[tuple[str, ...]]): Named value for default origins.
        ALLOW_METHODS (Final[tuple[str, ...]]): Named value for allow methods.
        ALLOW_HEADERS (Final[tuple[str, ...]]): Named value for allow headers.
        ALLOW_CREDENTIALS (Final[bool]): Named value for allow credentials.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.cors import CORS
        >>> hasattr(CORS, "DEFAULT_ORIGINS")
        True
    """

    DEFAULT_ORIGINS: Final[tuple[str, ...]] = (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    )
    ALLOW_METHODS: Final[tuple[str, ...]] = (
        HTTPMethod.GET,
        HTTPMethod.POST,
        HTTPMethod.PUT,
        HTTPMethod.PATCH,
        HTTPMethod.DELETE,
        HTTPMethod.OPTIONS,
    )
    ALLOW_HEADERS: Final[tuple[str, ...]] = (
        HTTPHeader.AUTHORIZATION,
        HTTPHeader.CONTENT_TYPE,
        HTTPHeader.ACCEPT,
        HTTPHeader.IF_NONE_MATCH,
        HTTPHeader.IDEMPOTENCY_KEY,
        HTTPHeader.X_REQUEST_ID,
        HTTPHeader.X_REFERENCE_ID,
        HTTPHeader.X_DEVICE_FINGERPRINT,
    )
    ALLOW_CREDENTIALS: Final[bool] = True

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
        return "CORS"
