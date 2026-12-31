"""Bound retries for safe reads from one external dependency.

Use one instance per dependency, shared for its lifetime. Never replay writes or reservations.

Class:
    ResilientReadUtility: Apply a total timeout, transient retry budget and circuit cooldown.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.performance.resilience import ResilientReadUtility
    >>> ResilientReadUtility().attempts
    2
"""

import asyncio
from collections.abc import Awaitable, Callable
from math import isfinite
from time import monotonic
from typing import TypeVar

from cachetools import TTLCache
from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_random_exponential

from utilities.performance.abstraction import IPerformanceUtility
from utilities.performance.runtime import measure

_T = TypeVar("_T")


class ResilientReadUtility(IPerformanceUtility):
    """Wrap an asynchronous read with Tenacity and a cachetools cooldown.

    Attributes:
        attempts (int): Total attempts allowed per read.
        seconds (float): Whole operation deadline in seconds.
        failures (int): Consecutive exhausted calls that open the circuit.

    Methods:
        read(operation, transient) (Any): Run an idempotent read within the retry budget.

    Example:
        >>> from utilities.performance.resilience import ResilientReadUtility
        >>> callable(ResilientReadUtility().read)
        True
    """

    def __init__(
        self,
        *,
        attempts: int = 2,
        seconds: float = 1.25,
        failures: int = 3,
        cooldown: float = 5,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        """Create a breaker scoped to one client and event loop.

        Args:
            attempts (int): Bound the number of invocations including the first.
            seconds (float): Total time including retries and backoff.
            failures (int): Exhausted calls before opening.
            cooldown (float): Time before a single recovery attempt may start.
            clock (Callable): Monotonic timer for the cooldown cache.

        Returns:
            None.

        Raises:
            ValueError: Invalid retry or cooldown budget.
        """
        if type(attempts) is not int or not 1 <= attempts <= 5 or type(failures) is not int or failures < 1:
            raise ValueError("Use 1–5 attempts and a positive failure threshold")
        if not all(isfinite(value) and value > 0 for value in (seconds, cooldown)):
            raise ValueError("Timeout and cooldown must be finite and positive")
        self.attempts, self.seconds, self.failures = attempts, seconds, failures
        self._cooldown = TTLCache(maxsize=1, ttl=cooldown, timer=clock)
        self._failed = 0
        self._generation = 0
        self._probing = False

    async def read(
        self, operation: Callable[[], Awaitable[_T]], transient: tuple[type[Exception], ...]
    ) -> _T:
        """Retry only declared transport failures and admit one probe after cooldown.

        Args:
            operation (Callable): Starts a fresh read on each attempt.
            transient (tuple): Exceptions safe to retry for this dependency.

        Returns:
            Any: The original result, including a valid cache miss.

        Raises:
            ConnectionError: The circuit is open.
            TimeoutError: The read exceeded its overall budget.
        """
        if self._probing or self._cooldown:
            raise ConnectionError("Read circuit is open")
        probe = self._failed >= self.failures
        self._probing = probe
        generation = self._generation
        attempts = AsyncRetrying(
            stop=stop_after_attempt(1 if probe else self.attempts),
            retry=retry_if_exception_type(transient),
            wait=wait_random_exponential(multiplier=0.025, max=0.1),
            reraise=True,
        )

        async def invoke():
            """Await both coroutine functions and ordinary callables returning awaitables.

            Args:
                None.

            Returns:
                Any: The dependency result.

            Raises:
                None.
            """
            return await operation()

        try:
            with measure("provider"):
                async with asyncio.timeout(self.seconds):
                    result = await attempts(invoke)
        except (*transient, TimeoutError):
            if generation == self._generation:
                self._failed += 1
                if self._failed >= self.failures:
                    self._cooldown["open"] = True
                    self._generation += 1
            raise
        else:
            if generation == self._generation:
                self._failed = 0
            return result
        finally:
            if probe:
                self._probing = False
