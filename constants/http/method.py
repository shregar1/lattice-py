from typing import Final

from constants.http.abstraction import IHTTPConstant


class HTTPMethod(IHTTPConstant):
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
        return "HTTPMethod"
