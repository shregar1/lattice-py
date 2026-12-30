"""Expose the installed bundle identity only to authenticated readiness probes.

Import ReleaseIdentity, installed_digest from scripts.release_identity.

Class:
    ReleaseIdentity: Snapshot at boot. The current symlink can change while a worker drains.

Method:
    installed_digest() (str | None): Return installed digest.

Var:
    None.

Example:
    >>> from scripts.release_identity import ReleaseIdentity
    >>> from inspect import signature
    >>> 'app' in signature(ReleaseIdentity).parameters
    True
"""

import re
import secrets
import sys
from pathlib import Path

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from scripts.abstraction import IScript
from utilities.request.client import route_path


def installed_digest() -> str | None:
    """Return installed digest.

    Args:
        None.

    Returns:
        str | None: Installed digest result.

    Raises:
        RuntimeError: Invalid installed release digest.
    """
    marker = Path(sys.prefix) / "lattice-release.sha256"
    if not marker.exists():
        return None
    digest = marker.read_text(encoding="ascii").strip()
    if not re.fullmatch("[a-f0-9]{64}", digest):
        raise RuntimeError("Invalid installed release digest")
    return digest


class ReleaseIdentity(IScript):
    """Snapshot at boot. The current symlink can change while a worker drains.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.
        stage (str): Decorator that records start, completion and failure events.
        digest (str): Digest.
        authorization (Any): Authorization.

    Methods:
        None.

    Example:
        >>> from scripts.release_identity import ReleaseIdentity
        >>> from inspect import signature
        >>> 'app' in signature(ReleaseIdentity).parameters
        True
    """

    def __init__(self, app: ASGIApp, *, stage: str, digest: str, token: str):
        """Initialize ReleaseIdentity.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            stage (str): Decorator that records start, completion and failure events.
            digest (str): Digest.
            token (str): Token associated with the operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app
        self.stage = stage
        self.digest = digest
        self.authorization = f"Bearer {token}".encode("ascii")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Invoke ReleaseIdentity with the supplied arguments.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if (
            scope["type"] != "http"
            or scope["method"] != "GET"
            or route_path(scope) != "/ready"
            or not secrets.compare_digest(
                Headers(scope=scope).get("authorization", "").encode("latin1"), self.authorization
            )
        ):
            await self.app(scope, receive, send)
            return

        async def identify(message: Message) -> None:
            """Identify release identity.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            if message["type"] == "http.response.start" and message["status"] == 200:
                headers = MutableHeaders(scope=message)
                headers["cache-control"] = "no-store"
                headers["x-lattice-stage"] = self.stage
                headers["x-lattice-release"] = self.digest
            await send(message)

        await self.app(scope, receive, identify)
