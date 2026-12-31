"""Share immutable results between synchronous callers in one process.

Import LocalCacheUtility from utilities.cache.local.

Class:
    LocalCacheUtility: Bound results by age and count and coalesce identical work.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.cache.local import LocalCacheUtility
    >>> LocalCacheUtility().get(("tenant", "artifact"), lambda: 42)
    42
"""

from collections.abc import Callable, Hashable
from math import isfinite
from threading import Condition, local
from typing import Any

from cachetools import TTLCache, cached

from utilities.cache.abstraction import ICacheUtility


class LocalCacheUtility(ICacheUtility):
    """Cache immutable values by fully scoped key, never retaining failed computations.

    Attributes:
        maximum (int): Maximum entries in this cache instance.
        seconds (float): Lifetime measured from completion of the computation.

    Methods:
        get(key, make) (Any): Return or compute the answer for a scoped key.
        clear() (None): Forget finished answers and detach pending work.

    Example:
        >>> from utilities.cache.local import LocalCacheUtility
        >>> LocalCacheUtility(maximum=8).maximum
        8
    """

    def __init__(self, seconds: float = 60, maximum: int = 128) -> None:
        """Create a cache local to a single owner and security boundary.

        Args:
            seconds (float): Positive finite lifetime in seconds.
            maximum (int): Positive key budget.

        Returns:
            None.

        Raises:
            ValueError: Either limit is invalid.
        """
        if not isfinite(seconds) or seconds <= 0 or type(maximum) is not int or maximum <= 0:
            raise ValueError("Use a positive finite TTL and positive integer capacity")
        self.seconds = seconds
        self.maximum = maximum
        self._local = local()
        self.clear()

    def get(self, key: Hashable, make: Callable[[], Any]) -> Any:
        """Use cachetools to share one successful calculation among concurrent callers.

        Args:
            key (Hashable): Include the resource version and all access dimensions.
            make (Callable): Compute an immutable value without reentering this key.

        Returns:
            Any: The shared immutable value.

        Raises:
            RuntimeError: The owner tries to wait on its own key.
        """
        # A recursive call with the same key would otherwise await its own result.
        if not hasattr(self._local, "active"):
            self._local.active = set()
        active = self._local.active
        if key in active:
            raise RuntimeError("Recursive cache lookup")
        active.add(key)
        try:
            return self._lookup(key, make)
        finally:
            active.remove(key)

    def clear(self) -> None:
        """Detach pending work and invalidate every completed value.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        # Replace the wrapper to detach in-flight computations. Simply clearing
        # its storage would allow a previously started calculation to refill it.
        self._lookup = cached(
            cache=TTLCache(maxsize=self.maximum, ttl=self.seconds),
            key=lambda key, make: key,
            condition=Condition(),
        )(lambda key, make: make())
