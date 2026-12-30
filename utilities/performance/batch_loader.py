"""Provide reusable batch loader operations.

Import BatchLoaderUtility, Key, Value from utilities.performance.batch_loader.

Class:
    BatchLoaderUtility: Provide reusable batch loader operations.

Method:
    None.

Var:
    Key (TypeVar): Key.
    Value (TypeVar): Value.

Example:
    >>> from utilities.performance.batch_loader import BatchLoaderUtility
    >>> hasattr(BatchLoaderUtility, "MAXIMUM_KEYS")
    True
"""

import asyncio
from collections.abc import Awaitable, Callable, Hashable, Mapping
from typing import Any, Generic, TypeVar

from utilities.performance.abstraction import IPerformanceUtility

Key = TypeVar("Key", bound=Hashable)
Value = TypeVar("Value")


# Turns one query for each row into one query for all of them. Keys asked for at the same moment
# are fetched together. Make a new one for each request: it remembers what it fetched.
class BatchLoaderUtility(IPerformanceUtility, Generic[Key, Value]):
    """Provide reusable batch loader operations.

    Attributes:
        MAXIMUM_KEYS (int): Named value for maximum keys.
        fetch (Callable[[list[Key]], Awaitable[Mapping[Key, Value]]]): Fetch.
        entity (str): Name used to identify the component within its layer.

    Methods:
        load(key) (Value | None): Load batch loader utility.
        load_many(keys) (list[Value | None]): Load many.

    Example:
        >>> from utilities.performance.batch_loader import BatchLoaderUtility
        >>> hasattr(BatchLoaderUtility, "MAXIMUM_KEYS")
        True
    """

    MAXIMUM_KEYS = 500

    # fetch gets the keys and gives what it found, by key.
    def __init__(
        self,
        fetch: Callable[[list[Key]], Awaitable[Mapping[Key, Value]]],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize BatchLoaderUtility with fetch, args, kwargs.

        Args:
            fetch (Callable[[list[Key]], Awaitable[Mapping[Key, Value]]]): Fetch.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.fetch = fetch
        self._asked: dict[Key, asyncio.Future[Value | None]] = {}
        self._waiting: list[Key] = []
        self._tasks: set[asyncio.Task[None]] = set()

    # None when there is nothing for the key.
    async def load(self, key: Key) -> Value | None:
        """Load batch loader utility.

        Args:
            key (Key): Lookup key for the requested entry.

        Returns:
            Value | None: Load result for BatchLoaderUtility.

        Raises:
            None.
        """
        if key not in self._asked:
            self._asked[key] = asyncio.get_running_loop().create_future()
            self._waiting.append(key)
            if len(self._waiting) == 1:
                task = asyncio.create_task(self._send())
                self._tasks.add(task)
                task.add_done_callback(self._tasks.discard)
        # One caller that gives up must not take the answer from the others.
        return await asyncio.shield(self._asked[key])

    async def load_many(self, keys: list[Key]) -> list[Value | None]:
        """Load many.

        Args:
            keys (list[Key]): Keys.

        Returns:
            list[Value | None]: Many returned to the caller.

        Raises:
            None.
        """
        return list(await asyncio.gather(*(self.load(key) for key in keys)))

    async def _send(self) -> None:
        # Lets everything that runs at this moment add its keys first.
        """Send batch loader utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        await asyncio.sleep(0)
        keys, self._waiting = self._waiting, []
        for start in range(0, len(keys), self.MAXIMUM_KEYS):
            some = keys[start : start + self.MAXIMUM_KEYS]
            try:
                found = await self.fetch(some)
            except Exception as exc:  # noqa: BLE001
                for key in some:
                    # Forgotten, so that it can be asked for again.
                    future = self._asked.pop(key)
                    if not future.done():
                        future.set_exception(exc)
                        future.exception()
                continue
            for key in some:
                if not self._asked[key].done():
                    self._asked[key].set_result(found.get(key))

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
        return "BatchLoaderUtility"
