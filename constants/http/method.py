"""Define the supported values for HTTP method.

Import HTTPMethod from constants.http.method.

Class:
    HTTPMethod: Define the supported values for HTTP method.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.http.method import HTTPMethod
    >>> hasattr(HTTPMethod, "GET")
    True
"""

from typing import Final

from constants.http.abstraction import IHTTPConstant


class HTTPMethod(IHTTPConstant):
    """Define the supported values for HTTP method.

    Attributes:
        GET (Final[str]): Named value for get.
        POST (Final[str]): Named value for post.
        PUT (Final[str]): Named value for put.
        PATCH (Final[str]): Named value for patch.
        DELETE (Final[str]): Named value for delete.
        HEAD (Final[str]): Named value for head.
        OPTIONS (Final[str]): Named value for options.
        QUERY (Final[str]): Named value for query.
        TRACE (Final[str]): Named value for trace.
        CONNECT (Final[str]): Named value for connect.
        WEBSOCKET (Final[str]): Named value for websocket.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.http.method import HTTPMethod
        >>> hasattr(HTTPMethod, "GET")
        True
    """

    GET: Final[str] = "GET"
    POST: Final[str] = "POST"
    PUT: Final[str] = "PUT"
    PATCH: Final[str] = "PATCH"
    DELETE: Final[str] = "DELETE"
    HEAD: Final[str] = "HEAD"
    OPTIONS: Final[str] = "OPTIONS"
    QUERY: Final[str] = "QUERY"
    TRACE: Final[str] = "TRACE"
    CONNECT: Final[str] = "CONNECT"
    # Not an HTTP method: it marks a WebSocket route.
    WEBSOCKET: Final[str] = "WEBSOCKET"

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
        return "HTTPMethod"
