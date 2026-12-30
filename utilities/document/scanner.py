"""Scan ephemeral upload bytes through a private clamd Unix socket before publication.

Import ScanUnavailable, DocumentScanner from utilities.document.scanner.

Class:
    ScanUnavailable: Define scan unavailable behavior for ServiceUnavailableException.
    DocumentScanner: Define document scanner behavior for IDocumentUtility.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.document.scanner import ScanUnavailable
    >>> ScanUnavailable.__name__
    'ScanUnavailable'
"""

import asyncio
from contextlib import suppress
from pathlib import Path

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException, ServiceUnavailableException
from utilities.document.abstraction import IDocumentUtility
from utilities.metrics import increment


class ScanUnavailable(ServiceUnavailableException):
    """Define scan unavailable behavior for ServiceUnavailableException.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.document.scanner import ScanUnavailable
        >>> ScanUnavailable.__name__
        'ScanUnavailable'
    """


class DocumentScanner(IDocumentUtility):
    """Define document scanner behavior for IDocumentUtility.

    Attributes:
        socket (Path): Socket.
        timeout (float): Maximum wait for the operation.

    Methods:
        ready() (bool): Return ready for DocumentScanner.
        scan(data) (None): Check document bytes before they are made available to readers.

    Example:
        >>> from utilities.document.scanner import DocumentScanner
        >>> callable(DocumentScanner.ready)
        True
    """

    def __init__(self, socket: Path, timeout: float = 15):
        """Initialize DocumentScanner with socket, timeout.

        Args:
            socket (Path): Socket.
            timeout (float): Maximum wait for the operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.socket = socket
        self.timeout = timeout

    async def _command(self, data: bytes | None) -> bytes:
        """Return command for DocumentScanner.

        Args:
            data (bytes | None): Input data for this operation.

        Returns:
            bytes: Result returned to the caller.

        Raises:
            None.
        """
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
        """Send document scanner.

        Args:
            writer (asyncio.StreamWriter): Writer.
            data (bytes | None): Input data for this operation.

        Returns:
            None.

        Raises:
            None.
        """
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
        """Return ready for DocumentScanner.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        try:
            return await self._command(None) == b"PONG\x00"
        except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            return False

    async def scan(self, data: bytes) -> None:
        """Check document bytes before they are made available to readers.

        Args:
            data (bytes): Input data for this operation.

        Returns:
            None.

        Raises:
            BadInputException: The document failed content scanning.
            ScanUnavailable: Document scanning is unavailable.
        """
        try:
            result = await self._command(data)
        except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            result = b""
        if result == b"stream: OK\x00":
            return
        if result.endswith(b" FOUND\x00"):
            increment("scanner_rejections")
            raise ExceptionDependency.create(BadInputException, "The document failed content scanning")
        increment("scanner_failures")
        raise ExceptionDependency.create(ScanUnavailable, "Document scanning is unavailable")
