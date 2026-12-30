"""Expose the installed bundle identity only to authenticated readiness probes."""

import re
import secrets
import sys
from pathlib import Path

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from scripts.abstraction import IScript
from utilities.request.client import route_path


def installed_digest() -> str | None:
    marker = Path(sys.prefix) / "lattice-release.sha256"
    if not marker.exists():
        return None
    digest = marker.read_text(encoding="ascii").strip()
    if not re.fullmatch("[a-f0-9]{64}", digest):
        raise RuntimeError("Invalid installed release digest")
    return digest


class ReleaseIdentity(IScript):
    """Snapshot at boot. The current symlink can change while a worker drains."""

    def __init__(self, app: ASGIApp, *, stage: str, digest: str, token: str):
        self.app = app
        self.stage = stage
        self.digest = digest
        self.authorization = f"Bearer {token}".encode("ascii")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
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
            if message["type"] == "http.response.start" and message["status"] == 200:
                headers = MutableHeaders(scope=message)
                headers["cache-control"] = "no-store"
                headers["x-lattice-stage"] = self.stage
                headers["x-lattice-release"] = self.digest
            await send(message)

        await self.app(scope, receive, identify)
