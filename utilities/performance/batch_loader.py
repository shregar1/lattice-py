import asyncio
from collections.abc import Awaitable, Callable, Hashable, Mapping
from typing import Any, Generic, TypeVar

from utilities.performance.abstraction import IPerformanceUtility

Key = TypeVar("Key", bound=Hashable)
Value = TypeVar("Value")


# Turns one query for each row into one query for all of them. Keys asked for at the same moment
# are fetched together. Make a new one for each request: it remembers what it fetched.
class BatchLoaderUtility(IPerformanceUtility, Generic[Key, Value]):
    MAXIMUM_KEYS = 500

    # fetch gets the keys and gives what it found, by key.
    def __init__(
        self,
        fetch: Callable[[list[Key]], Awaitable[Mapping[Key, Value]]],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.fetch = fetch
        self._asked: dict[Key, asyncio.Future[Value | None]] = {}
        self._waiting: list[Key] = []
        self._tasks: set[asyncio.Task[None]] = set()

    # None when there is nothing for the key.
    async def load(self, key: Key) -> Value | None:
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
        return list(await asyncio.gather(*(self.load(key) for key in keys)))

    async def _send(self) -> None:
        # Lets everything that runs at this moment add its keys first.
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
        return "BatchLoaderUtility"
