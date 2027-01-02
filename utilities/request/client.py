"""Provide client request utilities operations.

Import route_path, trusted_proxies, client_ip from utilities.request.client.

Class:
    None.

Method:
    route_path(scope) (str): Match the path seen by the router, stripping only a complete ASGI mount prefix.
    trusted_proxies() (tuple[IPv4Network | IPv6Network, ...]): Return trusted proxies.
    client_ip(request) (str): Return client ip.
    device_id(connection) (str | None): Return device id.

Var:
    None.

Example:
    >>> from utilities.request.client import route_path
    >>> from inspect import signature
    >>> 'scope' in signature(route_path).parameters
    True
"""

from functools import lru_cache
from ipaddress import IPv4Network, IPv6Network, ip_address, ip_network

from starlette.requests import HTTPConnection
from starlette.types import Scope

from constants.middleware.header import MiddlewareHeader
from constants.middleware.websocket import WebSocketLimit
from utilities.env import first_env


def route_path(scope: Scope) -> str:
    """Match the path seen by the router, stripping only a complete ASGI mount prefix.

    Args:
        scope (Scope): Context shared for this operation.

    Returns:
        str: Route path result.

    Raises:
        None.
    """
    path = scope["path"]
    root = scope.get("root_path", "")
    if root and (path == root or path.startswith(root + "/")):
        return path[len(root) :]
    return path


@lru_cache(maxsize=4)
def _networks(config: str) -> tuple[IPv4Network | IPv6Network, ...]:
    """Return networks.

    Args:
        config (str): Settings used to initialize the component.

    Returns:
        tuple[IPv4Network | IPv6Network, ...]: Networks result.

    Raises:
        None.
    """
    return tuple(ip_network(part.strip()) for part in config.split(",") if part.strip())


def trusted_proxies() -> tuple[IPv4Network | IPv6Network, ...]:
    """Return trusted proxies.

    Args:
        None.

    Returns:
        tuple[IPv4Network | IPv6Network, ...]: Trusted proxies result.

    Raises:
        None.
    """
    return _networks(first_env("TRUSTED_PROXY_CIDRS", default=""))


def client_ip(request: HTTPConnection) -> str:
    """Return client ip.

    Args:
        request (HTTPConnection): Incoming request and its scoped state.

    Returns:
        str: Client ip result.

    Raises:
        None.
    """
    try:
        peer = ip_address(request.client.host if request.client else "")
    except ValueError:
        return "unknown"
    trusted = trusted_proxies()
    # A proxy may append its own header line. Repeated lines form one list in order.
    chain = ",".join(request.headers.getlist("x-forwarded-for"))
    # Walk back through the forwarded chain only while each hop is a proxy we trust.
    for hop in reversed(chain.split(",")):
        if not any(peer in network for network in trusted):
            break
        try:
            peer = ip_address(hop.strip())
        except ValueError:
            break
    return str(peer)


def device_id(connection: HTTPConnection) -> str | None:
    """Return device id.

    Args:
        connection (HTTPConnection): Open database connection for this unit of work.

    Returns:
        str | None: Device returned to the caller.

    Raises:
        None.
    """
    device = connection.headers.get(MiddlewareHeader.DEVICE_ID)
    if connection.scope["type"] == "websocket":
        # A browser cannot set headers on a WebSocket.
        device = device or connection.query_params.get(WebSocketLimit.DEVICE_PARAM)
    return device
