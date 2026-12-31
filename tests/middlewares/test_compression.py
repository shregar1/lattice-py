"""Exercise the middleware at the ASGI boundary before HTTP clients decode response bodies.

Run with python -m pytest tests/middlewares/test_compression.py.

Class:
    CompressionTests: Test provider selection, HTTP negotiation and response integrity.

Method:
    None.

Var:
    BODY (bytes): Repetitive JSON representation.

Example:
    None.
"""

import gzip
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from starlette.datastructures import Headers
from starlette.responses import Response

from app import Application
from configurations.runtime import Settings
from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from exceptions.app import BadInputException, PayloadTooLargeException
from factories.utility import UtilityFactory
from middlewares.response.compression import CompressionMiddleware
from tests.middlewares.abstraction import IMiddlewareTest
from tests.test_runtime import credentials, running
from utilities.compression import PayloadCompressionUtility, ZstdUtility

BODY = b'["' + b"data" * 1024 + b'"]'


class CompressionTests(IMiddlewareTest, unittest.IsolatedAsyncioTestCase):
    """Exercise negotiated compression without opening a socket.

    Attributes:
        None.

    Methods:
        test_preferences() (None): Client weights and ordered server preferences.
        test_configuration() (None): Factory selection and strict configuration.
        test_gzip() (None): Verify bytes, length, validators and fallback.
        test_exclusions() (None): Check unsafe and streaming responses.
        test_configured_stack() (None): Exercise settings through the authenticated application.
        test_optional_codecs() (None): Exercise installed codecs and detect missing packages.

    Example:
        None.
    """

    async def _get(
        self,
        accept,
        policy,
        *,
        body=BODY,
        path="/products",
        method="GET",
        headers=(),
        status=200,
        stream=False,
    ):
        """Feed ASGI frames through the application middleware.

        Args:
            accept (str): Client Accept-Encoding header.
            policy (Any): Configured payload utility.
            body (bytes): Body frame.
            path (str): URL path.
            method (str): HTTP method.
            headers (tuple): Additional response fields.
            status (int): Response status.
            stream (bool): Follow the first frame with a second one.

        Returns:
            tuple: Status, headers and body.

        Raises:
            AssertionError: A stream is delayed or reordered.
        """
        scope = {
            "type": "http",
            "path": path,
            "method": method,
            "headers": [(b"accept-encoding", accept.encode())],
        }
        fields = [(b"content-type", b"application/json"), (b"etag", b'"strong"'), *headers]
        sink = AsyncMock()

        async def respond(scope, receive, send):
            """Emit the test representation.

            Args:
                scope (dict): Current request.
                receive (Any): Unused input stream.
                send (Any): Response callback.

            Returns:
                None.

            Raises:
                AssertionError: The first stream chunk was buffered.
            """
            await send({"type": "http.response.start", "status": status, "headers": fields})
            await send({"type": "http.response.body", "body": body, "more_body": stream})
            if stream:
                self.assertEqual(sink.await_count, 2)
                await send({"type": "http.response.body", "body": b"end"})

        await CompressionMiddleware(respond, compressor=policy)(scope, AsyncMock(), sink)
        start, first, *rest = [call.args[0] for call in sink.await_args_list]
        self.assertEqual([event["body"] for event in rest], [b"end"] if stream else [])
        return start["status"], Headers(raw=start["headers"]), first["body"]

    def test_preferences(self):
        """Honor weights, wildcard exclusions and explicit identity preferences.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        select = PayloadCompressionUtility.negotiate
        order = ("br", "gzip", "zstd")
        for fields, choice in (
            ([], (None, True)),
            (["gzip", "br"], ("br", True)),
            (["gzip;q=1, BR;q=0.1"], ("gzip", True)),
            (["*;q=0.8, br;q=0"], ("gzip", True)),
            (["*;q=0", "zstd"], ("zstd", False)),
            (["gzip;q=0.1, identity;q=0.9"], (None, True)),
            (["gzip;q=invalid,br;q=2"], (None, True)),
            (["gzip", "gzip;q=0"], (None, True)),
            (["identity;q=0, *;q=0"], (None, False)),
            (["*;q=0, identity;q=1"], (None, True)),
        ):
            with self.subTest(fields=fields):
                self.assertEqual(select(fields, order), choice)
        self.assertEqual(select(["br,gzip"], ("gzip", "br")), ("gzip", True))

    def test_configuration(self):
        """Validate the policy at startup and resolve codecs via the registered providers.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        for names in ("", "brotli", "gzip,GZIP", "br,off", "gzip,", "identity,zstd"):
            with self.subTest(names=names), self.assertRaises(ValueError):
                PayloadCompressionUtility(names)
        for threshold in (-1, 0.1, False):
            with self.assertRaises(ValueError):
                PayloadCompressionUtility("gzip", threshold)
        self.assertEqual(PayloadCompressionUtility("identity").providers, {})
        with patch.dict(os.environ, HTTP_COMPRESSION="Gzip", HTTP_COMPRESSION_MIN_BYTES="500"):
            settings = Settings.from_env()
            policy = UtilityDependency(Utility.PAYLOAD_COMPRESSION).resolve(
                algorithms=settings.http_compression,
                minimum_bytes=settings.http_compression_min_bytes,
            )
            self.assertEqual(policy.minimum_bytes, 500)
            self.assertEqual(tuple(policy.providers), ("gzip",))
        custom = object()
        with patch.dict(UtilityFactory.options(), {"gzip": custom}):
            self.assertIs(PayloadCompressionUtility("gzip").providers["gzip"], custom)
        with self.assertRaises(ValueError):
            Settings(http_compression="gzip,unknown")
        with self.assertRaises(ValueError):
            Settings(http_compression_min_bytes=-1)

    async def test_gzip(self):
        """Check raw bytes, no expansion and refusal when plain JSON is forbidden.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        policy = PayloadCompressionUtility("gzip", len(BODY))
        status, headers, raw = await self._get("br,gzip", policy, headers=((b"vary", b"Origin"),))
        self.assertEqual(status, 200)
        self.assertEqual(headers["content-encoding"], "gzip")
        self.assertEqual(headers["etag"], 'W/"strong"')
        self.assertEqual(int(headers["content-length"]), len(raw))
        self.assertEqual(gzip.decompress(raw), BODY)
        self.assertEqual(",".join(headers.getlist("vary")).replace(" ", "").lower(), "origin,accept-encoding")
        for accept in ("br", "gzip;q=0", "identity"):
            status, headers, raw = await self._get(accept, policy)
            self.assertEqual(raw, BODY)
            self.assertNotIn("content-encoding", headers)
            self.assertIn("accept-encoding", headers["vary"].lower())
        status, headers, raw = await self._get("br,identity;q=0", policy)
        self.assertEqual((status, raw), (406, b""))
        self.assertEqual(headers["content-length"], "0")
        self.assertNotIn("etag", headers)
        status, headers, raw = await self._get("gzip,identity;q=0", policy, body=b"[]")
        self.assertEqual(gzip.decompress(raw), b"[]")
        for minimum in (0, 1024):
            status, headers, raw = await self._get(
                "gzip", PayloadCompressionUtility("gzip", minimum), body=b"[]"
            )
            self.assertNotIn("content-encoding", headers)
            self.assertEqual(raw, b"[]")

    async def test_exclusions(self):
        """Preserve framing, protected endpoints, range requests and downstream encodings.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        policy = PayloadCompressionUtility("gzip")
        for options in (
            {"method": "POST"},
            {"stream": True},
            {"status": 206},
            {"status": 503},
            {"headers": [(b"set-cookie", b"session=issued")]},
            {"headers": [(b"cache-control", b"private"), (b"cache-control", b"no-transform")]},
            {"headers": [(b"content-range", b"bytes 0-1/9")]},
            {"headers": [(b"content-encoding", b"br")]},
        ):
            with self.subTest(options=options):
                _, headers, raw = await self._get("gzip", policy, **options)
                self.assertEqual(raw, BODY)
                self.assertNotEqual(headers.get("content-encoding"), "gzip")
        _, headers, raw = await self._get("gzip", PayloadCompressionUtility("off"))
        self.assertEqual(raw, BODY)
        self.assertNotIn("content-encoding", headers)

    async def test_optional_codecs(self):
        """Use each installed codec on a multi-kilobyte response.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        for coding in ("br", "zstd"):
            with self.subTest(coding=coding):
                try:
                    if coding == "br":
                        from brotli import decompress
                    else:
                        try:
                            from compression.zstd import decompress
                        except ImportError:
                            from zstandard import decompress
                except ImportError:
                    with self.assertRaises(ValueError):
                        PayloadCompressionUtility(coding)
                    continue
                body = BODY * 32
                _, headers, raw = await self._get(coding, PayloadCompressionUtility(coding), body=body)
                self.assertEqual(headers["content-encoding"], coding)
                self.assertEqual(decompress(raw), body)

                if coding == "zstd":
                    self.assertEqual(ZstdUtility.decompress_now(raw, limit=len(body)), body)
                    with self.assertRaises(PayloadTooLargeException):
                        ZstdUtility.decompress_now(raw, limit=8)
                    with self.assertRaises(BadInputException):
                        ZstdUtility.decompress_now(b"invalid")

    async def test_configured_stack(self):
        """Check that preferences reach the live ASGI chain through the factory.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        with TemporaryDirectory() as folder:
            settings = Settings(
                local_directory=Path(folder), http_compression="gzip,br", http_compression_min_bytes=128
            )
            app = Application(settings)
            app.get("/buffered")(lambda: Response(BODY, media_type="application/json"))
            async with running(app) as client:
                headers = {**credentials(app), "Accept-Encoding": "br,gzip"}
                async with client.stream("GET", "/buffered", headers=headers) as response:
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.headers["content-encoding"], "gzip")
                    raw = b"".join([part async for part in response.aiter_raw()])
                    self.assertEqual(gzip.decompress(raw), BODY)
