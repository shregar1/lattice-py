"""Provide reusable access cache operations.

Import AccessCacheUtility from utilities.performance.access_cache.

Class:
    AccessCacheUtility: Provide reusable access cache operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.performance.access_cache import AccessCacheUtility
    >>> from inspect import signature
    >>> 'name' in signature(AccessCacheUtility.key).parameters
    True
"""

import asyncio
import hashlib
import json
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from typing import Any

from utilities.performance.abstraction import IPerformanceUtility


# Keeps answers for a short time. Who asked is always part of the key: a cache that leaves it out
# gives one person's answer to another. Callers that want the same answer at once share one run.
class AccessCacheUtility(IPerformanceUtility):
    """Provide reusable access cache operations.

    Attributes:
        seconds (float): Seconds.
        maximum (int): Maximum.
        entity (str): Name used to identify the component within its layer.

    Methods:
        key(name, access, inputs) (str): Return key for AccessCacheUtility.
        get(name, access, inputs, make) (Any): Get access cache utility.
        clear() (None): Clear access cache utility.

    Example:
        >>> from utilities.performance.access_cache import AccessCacheUtility
        >>> from inspect import signature
        >>> 'name' in signature(AccessCacheUtility.key).parameters
        True
    """

    def __init__(
        self,
        seconds: float,
        maximum: int = 1000,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize AccessCacheUtility.

        Args:
            seconds (float): Seconds.
            maximum (int): Maximum.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.seconds = seconds
        self.maximum = maximum
        self._answers: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._running: dict[str, asyncio.Task[Any]] = {}

    # access: everything that decides what this person may see, such as tenant, user and scopes.
    # inputs: everything else that changes the answer.
    @staticmethod
    def key(name: str, access: dict[str, Any], inputs: dict[str, Any]) -> str:
        """Return key for AccessCacheUtility.

        Args:
            name (str): Name that identifies the requested item.
            access (dict[str, Any]): Access.
            inputs (dict[str, Any]): Inputs required by the operation.

        Returns:
            str: Key result for AccessCacheUtility.

        Raises:
            ValueError: Say who is asking: an answer without it could reach someone else.
        """
        if not access or any(value is None for value in access.values()):
            raise ValueError("Say who is asking: an answer without it could reach someone else")
        parts = json.dumps([name, access, inputs], sort_keys=True, default=str)
        return hashlib.sha256(parts.encode()).hexdigest()

    # The answer is shared, so it must not be changed.
    async def get(
        self,
        name: str,
        access: dict[str, Any],
        inputs: dict[str, Any],
        make: Callable[[], Awaitable[Any]],
    ) -> Any:
        """Get access cache utility.

        Args:
            name (str): Name that identifies the requested item.
            access (dict[str, Any]): Access.
            inputs (dict[str, Any]): Inputs required by the operation.
            make (Callable[[], Awaitable[Any]]): Make.

        Returns:
            Any: Get result for AccessCacheUtility.

        Raises:
            None.
        """
        key = self.key(name, access, inputs)
        ends, answer = self._answers.get(key, (0.0, None))
        if ends > time.monotonic():
            self._answers.move_to_end(key)
            return answer
        if key not in self._running:
            task = asyncio.ensure_future(self._make(key, make))
            self._running[key] = task
            task.add_done_callback(lambda _: self._running.pop(key, None))
        return await asyncio.shield(self._running[key])

    def clear(self) -> None:
        """Clear access cache utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self._answers.clear()

    # An error is not kept.
    async def _make(self, key: str, make: Callable[[], Awaitable[Any]]) -> Any:
        """Return make for AccessCacheUtility.

        Args:
            key (str): Lookup key for the requested entry.
            make (Callable[[], Awaitable[Any]]): Make.

        Returns:
            Any: Answer returned to the caller.

        Raises:
            None.
        """
        answer = await make()
        self._answers[key] = (time.monotonic() + self.seconds, answer)
        self._answers.move_to_end(key)
        while len(self._answers) > self.maximum:
            self._answers.popitem(last=False)
        return answer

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
        return "AccessCacheUtility"
