"""Provide reusable attempt guard operations.

Import AttemptGuardUtility from utilities.security.attempt_guard.

Class:
    AttemptGuardUtility: Provide reusable attempt guard operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.attempt_guard import AttemptGuardUtility
    >>> hasattr(AttemptGuardUtility, "MAXIMUM_ENTRIES")
    True
"""

import hashlib
import time
from collections import OrderedDict
from threading import Lock
from typing import Any

from redis.exceptions import RedisError

from dependencies.exception import ExceptionDependency
from exceptions.app import TooManyRequestsException
from startup import logger
from utilities.security.abstraction import ISecurityUtility


# Counts guesses against the thing being guessed, such as one account, however many requests,
# addresses or names for the same field they come in with. With Redis all processes count
# together; without it each process counts for itself.
class AttemptGuardUtility(ISecurityUtility):
    """Provide reusable attempt guard operations.

    Attributes:
        MAXIMUM_ENTRIES (int): Named value for maximum entries.
        PREFIX (str): Named value for prefix.
        COUNT (str): Named value for count.
        redis_client (Any | None): Redis client.
        entity (str): Name used to identify the component within its layer.

    Methods:
        count(purpose, subject, limit, seconds) (None): Count attempt guard utility.
        forget(purpose, subject) (None): Process forget for AttemptGuardUtility.
        use_once(purpose, subject, seconds) (bool): Use once.

    Example:
        >>> from utilities.security.attempt_guard import AttemptGuardUtility
        >>> hasattr(AttemptGuardUtility, "MAXIMUM_ENTRIES")
        True
    """

    MAXIMUM_ENTRIES = 10_000
    PREFIX = "attempt"
    # One step in Redis, so that guesses sent at the same moment are all counted.
    COUNT = """
local used = redis.call('INCR', KEYS[1])
if used == 1 then redis.call('PEXPIRE', KEYS[1], ARGV[1]) end
return used
"""

    # redis_client: an asyncio client of the redis package.
    def __init__(self, redis_client: Any | None = None, *args: Any, **kwargs: Any) -> None:
        """Initialize AttemptGuardUtility with redis_client, args, kwargs.

        Args:
            redis_client (Any | None): Redis client.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.redis_client = redis_client
        self._entries: OrderedDict[str, tuple[int, float]] = OrderedDict()
        self._lock = Lock()

    # Call it before the guess is checked. The guess counts, right or wrong.
    async def count(self, purpose: str, subject: str, limit: int, seconds: int) -> None:
        """Count attempt guard utility.

        Args:
            purpose (str): Purpose.
            subject (str): Subject.
            limit (int): Upper bound enforced by the operation.
            seconds (int): Seconds.

        Returns:
            None.

        Raises:
            TooManyRequestsException: Too many attempts. Try again later.
        """
        if await self._add(self._key(purpose, subject), seconds) > limit:
            raise ExceptionDependency.create(TooManyRequestsException, "Too many attempts. Try again later.")

    # After a right guess.
    async def forget(self, purpose: str, subject: str) -> None:
        """Process forget for AttemptGuardUtility.

        Args:
            purpose (str): Purpose.
            subject (str): Subject.

        Returns:
            None.

        Raises:
            None.
        """
        key = self._key(purpose, subject)
        if self.redis_client is not None:
            try:
                await self.redis_client.delete(key)
            except (RedisError, OSError) as problem:
                logger.warning(f"An attempt count stays in Redis: {type(problem).__name__}")
        with self._lock:
            self._entries.pop(key, None)

    # True only the first time, so that a code or a signed message cannot be sent again.
    async def use_once(self, purpose: str, subject: str, seconds: int) -> bool:
        """Use once.

        Args:
            purpose (str): Purpose.
            subject (str): Subject.
            seconds (int): Seconds.

        Returns:
            bool: Whether the use once check succeeds.

        Raises:
            None.
        """
        return await self._add(self._key(purpose, f"once:{subject}"), seconds) == 1

    async def _add(self, key: str, seconds: int) -> int:
        """Add attempt guard utility.

        Args:
            key (str): Lookup key for the requested entry.
            seconds (int): Seconds.

        Returns:
            int: Add result for AttemptGuardUtility.

        Raises:
            None.
        """
        if self.redis_client is not None:
            try:
                return int(await self.redis_client.eval(self.COUNT, 1, key, seconds * 1000))
            except (RedisError, OSError) as problem:
                # This process goes on counting for itself.
                logger.warning(f"Attempts are counted without Redis: {type(problem).__name__}")
        now = time.monotonic()
        with self._lock:
            used, ends = self._entries.pop(key, (0, 0.0))
            if ends <= now:
                used, ends = 0, now + seconds
            self._entries[key] = (used + 1, ends)
            if len(self._entries) > self.MAXIMUM_ENTRIES:
                self._make_room(now)
            return used + 1

    # Running entries are kept: throwing them out would let someone reset a count by filling it up.
    def _make_room(self, now: float) -> None:
        """Process make room for AttemptGuardUtility.

        Args:
            now (float): Reference time for the check.

        Returns:
            None.

        Raises:
            TooManyRequestsException: Too many attempts. Try again later.
        """
        for key in [key for key, (_, ends) in self._entries.items() if ends <= now]:
            del self._entries[key]
        if len(self._entries) > self.MAXIMUM_ENTRIES:
            self._entries.popitem()
            raise ExceptionDependency.create(TooManyRequestsException, "Too many attempts. Try again later.")

    # The subject can be a code or an address, so only its hash is kept.
    @classmethod
    def _key(cls, purpose: str, subject: str) -> str:
        """Return key for AttemptGuardUtility.

        Args:
            purpose (str): Purpose.
            subject (str): Subject.

        Returns:
            str: Key result for AttemptGuardUtility.

        Raises:
            None.
        """
        return f"{cls.PREFIX}:{purpose}:{hashlib.sha256(subject.encode()).hexdigest()}"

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
        return "AttemptGuardUtility"
