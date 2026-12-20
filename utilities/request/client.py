from functools import lru_cache
from ipaddress import IPv4Network, IPv6Network, ip_address, ip_network

from starlette.requests import HTTPConnection

from constants.middleware.header import MiddlewareHeader
from constants.middleware.websocket import WebSocketLimit
from utilities.env import first_env


@lru_cache(maxsize=4)
def _networks(config: str) -> tuple[IPv4Network | IPv6Network, ...]:
    return tuple(ip_network(part.strip()) for part in config.split(",") if part.strip())


def client_ip(request: HTTPConnection) -> str:
    try:
        peer = ip_address(request.client.host if request.client else "")
    except ValueError:
        return "unknown"
    trusted = _networks(first_env("TRUSTED_PROXY_CIDRS", default=""))
    # Walk back through the forwarded chain only while each hop is a proxy we trust.
    for hop in reversed(request.headers.get("x-forwarded-for", "").split(",")):
        if not any(peer in network for network in trusted):
            break
        try:
            peer = ip_address(hop.strip())
        except ValueError:
            break
    return str(peer)


def device_id(connection: HTTPConnection) -> str | None:
    device = connection.headers.get(MiddlewareHeader.DEVICE_ID)
    if connection.scope["type"] == "websocket":
        # A browser cannot set headers on a WebSocket.
        device = device or connection.query_params.get(WebSocketLimit.DEVICE_PARAM)
    return device
