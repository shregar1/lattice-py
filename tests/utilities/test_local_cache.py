"""Test scoped single-flight caches and atomic streaming export publication.

Run python -m unittest tests.utilities.test_local_cache.

Class:
    LocalCacheTests: Exercise synchronous cache and file boundaries.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from time import sleep
from unittest import TestCase
from unittest.mock import AsyncMock, Mock

from factories.utility import UtilityFactory
from tests.utilities.abstraction import IUtilityTest


class LocalCacheTests(IUtilityTest, TestCase):
    """Exercise cache limits, concurrent work and private publication.

    Attributes:
        None.

    Methods:
        test_lru_ttl_and_failure() (None): Verify eviction, expiry and failed lookup retries.
        test_concurrent_clear() (None): Detach work originating before invalidation.
        test_shared_work() (None): Verify computation count under concurrent reads.
        test_scoped_async_work() (None): Check task sharing and access isolation.
        test_stream() (None): Verify relation streaming and file formats.
        test_atomic_write() (None): Verify interrupted writes and no replacement.

    Example:
        None.
    """

    def test_lru_ttl_and_failure(self):
        """Verify eviction, expiry and failed lookup retries.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        provider = UtilityFactory().get_class("local_cache")
        for ttl, size in ((0, 1), (float("inf"), 1), (1, 0), (1, 0.5)):
            with self.assertRaises(ValueError):
                provider(seconds=ttl, maximum=size)
        cache = provider(maximum=2)
        loader = Mock(side_effect=[1, 2, 3, 4])
        self.assertEqual([cache.get(k, loader) for k in "abacb"], [1, 2, 1, 3, 4])
        short = provider(seconds=0.005)
        self.assertEqual(short.get("x", lambda: 1), 1)
        sleep(0.01)
        self.assertEqual(short.get("x", lambda: 2), 2)
        with self.assertRaises(ValueError):
            cache.get("bad", Mock(side_effect=ValueError("rollback")))
        self.assertEqual(cache.get("bad", lambda: 3), 3)
        with self.assertRaises(RuntimeError):
            cache.get("loop", lambda: cache.get("loop", lambda: 1))

    def test_concurrent_clear(self):
        """Detach work originating before invalidation.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        cache = UtilityFactory().get_instance("local_cache")
        started, finish = Event(), Event()

        def before_clear():
            """Hold an outstanding result until the second generation has filled.

            Args:
                None.

            Returns:
                int: Original value.

            Raises:
                AssertionError: The invalidation never completed.
            """
            started.set()
            self.assertTrue(finish.wait(3))
            return 1

        with ThreadPoolExecutor(1) as worker:
            old = worker.submit(cache.get, "key", before_clear)
            try:
                self.assertTrue(started.wait(3))
                cache.clear()
                self.assertEqual(cache.get("key", lambda: 2), 2)
            finally:
                finish.set()
            self.assertEqual(old.result(timeout=3), 1)
        self.assertEqual(cache.get("key", lambda: 3), 2)

    def test_shared_work(self):
        """Verify computation count under concurrent reads.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        cache = UtilityFactory().get_instance("local_cache")
        loader = Mock(side_effect=lambda: sleep(0.02) or 42)
        with ThreadPoolExecutor(8) as pool:
            answers = list(pool.map(lambda _: cache.get("product", loader), range(16)))
        self.assertEqual(answers, [42] * 16)
        loader.assert_called_once_with()

    def test_atomic_write(self):
        """Verify interrupted writes and no replacement.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        writer = UtilityFactory().get_class("export")
        with TemporaryDirectory() as root:
            target = Path(root) / "output.csv"
            with self.assertRaises(ValueError), writer.destination(target.with_suffix(".exe")):
                self.fail("Unknown extension was accepted")
            with self.assertRaises(RuntimeError), writer.destination(target) as staging:
                staging.write_bytes(b"partial")
                self.assertFalse(target.exists())
                raise RuntimeError("interrupted")
            self.assertEqual(list(Path(root).iterdir()), [])
            with self.assertRaises(FileExistsError), writer.destination(target) as staging:
                staging.write_bytes(b"late")
                target.write_bytes(b"winner")
            self.assertEqual(target.read_bytes(), b"winner")
            with self.assertRaises(FileExistsError), writer.destination(target):
                self.fail("Existing file was overwritten")

    def test_scoped_async_work(self):
        """Check task sharing and access isolation.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """

        async def exercise():
            """Run requests in one event loop.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            cache = UtilityFactory().get_instance("access_cache", seconds=60, maximum=8)
            a, b = {"tenant": "a"}, {"tenant": "b"}
            make = AsyncMock(side_effect=[1, 2, ValueError("rollback"), 3])
            self.assertEqual(
                await asyncio.gather(*(cache.get("items", a, {}, make) for _ in range(8))), [1] * 8
            )
            self.assertEqual(await cache.get("items", b, {}, make), 2)
            cache.clear()
            with self.assertRaises(ValueError):
                await cache.get("items", a, {}, make)
            self.assertEqual(await cache.get("items", a, {}, make), 3)
            with self.assertRaises(ValueError):
                await cache.get("items", {}, {}, make)
            self.assertEqual(make.await_count, 4)

        asyncio.run(exercise())

    def test_stream(self):
        """Verify relation streaming and file formats.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        writer = UtilityFactory().get_instance("export")
        relation = Mock(columns=["key", "value"])
        relation.fetchmany.side_effect = [[(1, "a")], [(2, "b")], []]
        with TemporaryDirectory() as root:
            target = Path(root) / "items.json"
            writer.write(relation, target)
            self.assertEqual(
                json.loads(target.read_text()), [{"key": 1, "value": "a"}, {"key": 2, "value": "b"}]
            )
            self.assertEqual(relation.fetchmany.call_count, 3)
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            for extension in ("csv", "parquet"):
                method = getattr(relation, "write_" + extension)
                method.side_effect = lambda path, **options: Path(path).write_bytes(b"complete")
                writer.write(relation, target.with_suffix("." + extension))
                method.assert_called_once()
                self.assertEqual(target.with_suffix("." + extension).read_bytes(), b"complete")
