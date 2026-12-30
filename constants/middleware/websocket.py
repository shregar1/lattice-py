"""Define websocket middleware constants types.

Import WebSocketLimit, WebSocketClose from constants.middleware.websocket.

Class:
    WebSocketLimit: Define the supported values for web socket limit.
    WebSocketClose: Define the supported values for web socket close.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.websocket import WebSocketLimit
    >>> hasattr(WebSocketLimit, "MAX_MESSAGE_BYTES")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant
from dependencies.dto import dto_type
from dtos.middleware.rate_limit import RateLimitDTO


class WebSocketLimit(IMiddlewareConstant):
    """Define the supported values for web socket limit.

    Attributes:
        MAX_MESSAGE_BYTES (Final[int]): Named value for max message bytes.
        MESSAGES (Final[RateLimitDTO]): Named value for messages.
        REFERENCE_PARAM (Final[str]): Named value for reference param.
        DEVICE_PARAM (Final[str]): Named value for device param.
        TOKEN_PROTOCOL (Final[str]): Named value for token protocol.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.websocket import WebSocketLimit
        >>> hasattr(WebSocketLimit, "MAX_MESSAGE_BYTES")
        True
    """

    MAX_MESSAGE_BYTES: Final[int] = 1024 * 1024
    # Messages one connection may send.
    MESSAGES: Final[RateLimitDTO] = dto_type(RateLimitDTO)(requests=60, window_seconds=10)

    # A browser cannot set headers on a WebSocket. The reference and device id may come in the query string.
    REFERENCE_PARAM: Final[str] = "reference_urn"
    DEVICE_PARAM: Final[str] = "device_id"
    # The access token may come as a subprotocol: new WebSocket(url, ["bearer", token]).
    TOKEN_PROTOCOL: Final[str] = "bearer"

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
        return "WebSocketLimit"


class WebSocketClose(IMiddlewareConstant):
    """Define the supported values for web socket close.

    Attributes:
        POLICY_VIOLATION (Final[int]): Named value for policy violation.
        MESSAGE_TOO_BIG (Final[int]): Named value for message too big.
        INTERNAL_ERROR (Final[int]): Named value for internal error.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.websocket import WebSocketClose
        >>> hasattr(WebSocketClose, "POLICY_VIOLATION")
        True
    """

    POLICY_VIOLATION: Final[int] = 1008
    MESSAGE_TOO_BIG: Final[int] = 1009
    INTERNAL_ERROR: Final[int] = 1011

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
        return "WebSocketClose"
