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

import hashlib
import json
from collections.abc import Awaitable, Callable
from math import isfinite
from typing import Any

from async_lru import alru_cache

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
        seconds: float = 60,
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
            ValueError: The entry count or lifetime is invalid.
        """
        super().__init__(*args, **kwargs)
        if not isfinite(seconds) or seconds <= 0 or type(maximum) is not int or maximum <= 0:
            raise ValueError("Use a positive finite TTL and positive integer capacity")
        self.seconds = seconds
        self.maximum = maximum
        self._lookup = alru_cache(maxsize=maximum, ttl=seconds, key=lambda key, make: key)(self._compute)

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
        return await self._lookup(key, make)

    def clear(self) -> None:
        """Clear access cache utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self._lookup.cache_clear()

    @staticmethod
    async def _compute(key: str, make: Callable[[], Awaitable[Any]]) -> Any:
        """Compute a miss without retaining the caller's function as a cache key.

        Args:
            key (str): Access-scoped request key used by async-lru.
            make (Callable): Factory for the shared immutable value.

        Returns:
            Any: Completed value for the permitted access scope.

        Raises:
            None.
        """
        return await make()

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
