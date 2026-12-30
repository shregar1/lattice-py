"""Provide reusable slow call operations.

Import SlowCallUtility from utilities.performance.slow_call.

Class:
    SlowCallUtility: Provide reusable slow call operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.performance.slow_call import SlowCallUtility
    >>> from inspect import signature
    >>> 'name' in signature(SlowCallUtility.watch).parameters
    True
"""

import time
from collections.abc import Iterator
from contextlib import contextmanager

from startup import logger
from utilities.performance.abstraction import IPerformanceUtility


# Logs what took longer than it should. The name is written by us and holds no values.
class SlowCallUtility(IPerformanceUtility):
    """Provide reusable slow call operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        watch(name, seconds=0.5) (Iterator[None]): Return watch for SlowCallUtility.

    Example:
        >>> from utilities.performance.slow_call import SlowCallUtility
        >>> from inspect import signature
        >>> 'name' in signature(SlowCallUtility.watch).parameters
        True
    """

    @staticmethod
    @contextmanager
    def watch(name: str, seconds: float = 0.5) -> Iterator[None]:
        """Return watch for SlowCallUtility.

        Args:
            name (str): Name that identifies the requested item.
            seconds (float): Seconds.

        Returns:
            Iterator[None]: Values yielded during watch.

        Raises:
            None.
        """
        start = time.perf_counter()
        try:
            yield
        finally:
            took = time.perf_counter() - start
            if took >= seconds:
                logger.warning(f"Slow: {name} took {took * 1000:.0f} ms")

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
        return "SlowCallUtility"
