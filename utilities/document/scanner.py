"""Scan ephemeral upload bytes through a private clamd Unix socket before publication."""

import asyncio
from contextlib import suppress
from pathlib import Path

from exceptions.http import BadInputException, HTTPException
from utilities.document.abstraction import IDocumentUtility
from utilities.metrics import increment


class ScanUnavailable(HTTPException):
    key = "SERVICE_UNAVAILABLE"
    http_status = 503


class DocumentScanner(IDocumentUtility):
    def __init__(self, socket: Path, timeout: float = 15):
        self.socket = socket
        self.timeout = timeout

    async def _command(self, data: bytes | None) -> bytes:
        async with asyncio.timeout(self.timeout):
            reader, writer = await asyncio.open_unix_connection(str(self.socket), limit=4096)
            try:
                try:
                    await self._send(writer, data)
                    result = await reader.readuntil(b"\x00")
                finally:
                    writer.close()
                with suppress(OSError):
                    await writer.wait_closed()
                return result
            except asyncio.CancelledError:
                # A stalled peer may never drain the buffered upload. The
                # caller's deadline also applies to transport shutdown.
                writer.transport.abort()
                raise

    @staticmethod
    async def _send(writer: asyncio.StreamWriter, data: bytes | None) -> None:
        if data is None:
            writer.write(b"zPING\x00")
        else:
            writer.write(b"zINSTREAM\x00")
            for offset in range(0, len(data), 65536):
                chunk = memoryview(data)[offset : offset + 65536]
                writer.write(len(chunk).to_bytes(4, "big"))
                writer.write(chunk)
                await writer.drain()
            writer.write(b"\x00" * 4)
        await writer.drain()

    async def ready(self) -> bool:
        try:
            return await self._command(None) == b"PONG\x00"
        except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            return False

    async def scan(self, data: bytes) -> None:
        try:
            result = await self._command(data)
        except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            result = b""
        if result == b"stream: OK\x00":
            return
        if result.endswith(b" FOUND\x00"):
            increment("scanner_rejections")
            raise BadInputException("The document failed content scanning")
        increment("scanner_failures")
        raise ScanUnavailable("Document scanning is unavailable")
