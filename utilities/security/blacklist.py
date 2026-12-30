"""Provide reusable blacklist operations.

Import BlacklistUtility from utilities.security.blacklist.

Class:
    BlacklistUtility: Provide reusable blacklist operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.blacklist import BlacklistUtility
    >>> from inspect import signature
    >>> 'repository' in signature(BlacklistUtility.start).parameters
    True
"""

import asyncio
from contextlib import suppress
from datetime import UTC, datetime
from ipaddress import ip_address, ip_network
from time import monotonic
from typing import Any

from constants.middleware.blacklist import Blacklist, BlacklistType
from constants.mongo import MongoSetting
from startup import logger
from utilities.metrics import increment
from utilities.security.abstraction import ISecurityUtility


# Every block is held in memory, so a request never waits for MongoDB.
class BlacklistUtility(ISecurityUtility):
    """Provide reusable blacklist operations.

    Attributes:
        refresh_seconds (Any): Refresh seconds.
        read_timeout_seconds (Any): Read timeout seconds.
        max_stale_seconds (float): Max stale seconds.
        repository (Any): Data access implementation for this operation.
        loaded_at (datetime | None): Time the record was loaded.
        ready (bool): Ready.
        entity (str): Name used to identify the component within its layer.

    Methods:
        start(repository) (None): Start blacklist utility.
        stop() (None): Stop blacklist utility.
        refresh() (None): Process refresh for BlacklistUtility.
        is_blocked(entry_type, value) (bool): Check whether is blocked.

    Example:
        >>> from utilities.security.blacklist import BlacklistUtility
        >>> from inspect import signature
        >>> 'repository' in signature(BlacklistUtility.start).parameters
        True
    """

    def __init__(
        self,
        refresh_seconds: float = Blacklist.REFRESH_SECONDS,
        *args: Any,
        max_stale_seconds: float = 300,
        read_timeout_seconds: float = MongoSetting.TIMEOUT_MS / 1000,
        **kwargs: Any,
    ) -> None:
        """Initialize BlacklistUtility.

        Args:
            refresh_seconds (float): Refresh seconds.
            args (Any): Additional positional arguments.
            max_stale_seconds (float): Max stale seconds.
            read_timeout_seconds (float): Read timeout seconds.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            ValueError: Blacklist intervals must be positive.
        """
        super().__init__(*args, **kwargs)
        if min(refresh_seconds, read_timeout_seconds, max_stale_seconds) <= 0:
            raise ValueError("Blacklist intervals must be positive")
        # Keep time for a full read before the last snapshot expires, even
        # when the configured freshness limit is shorter than the default poll.
        self.refresh_seconds = min(refresh_seconds, max_stale_seconds / 2)
        self.read_timeout_seconds = min(read_timeout_seconds, max_stale_seconds / 4)
        self.max_stale_seconds = max_stale_seconds
        self._loaded_monotonic: float | None = None
        self._stale_reported = False
        self.repository: Any = None
        self.loaded_at: datetime | None = None
        self._task: asyncio.Task | None = None
        self._values: dict[tuple[str, str], datetime | None] = {}
        self._networks: list[tuple[Any, datetime | None]] = []

    async def start(self, repository: Any) -> None:
        """Start blacklist utility.

        Args:
            repository (Any): Data access implementation for this operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.repository = repository
        self.loaded_at = None
        self._loaded_monotonic = None
        self._stale_reported = False
        await self.refresh()
        self._task = asyncio.create_task(self._poll())

    @property
    def ready(self) -> bool:
        """Return ready for BlacklistUtility.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        return self.repository is None or (self._loaded_monotonic is not None and not self._is_stale())

    def _is_stale(self) -> bool:
        """Return is stale for BlacklistUtility.

        Args:
            None.

        Returns:
            bool: Whether the is stale check succeeds.

        Raises:
            None.
        """
        if self._loaded_monotonic is None or monotonic() - self._loaded_monotonic < self.max_stale_seconds:
            return False
        if not self._stale_reported:
            self._stale_reported = True
            increment("blacklist_stale")
            logger.error(f"Blacklist snapshot expired, last success {self.loaded_at}")
        return True

    async def _poll(self) -> None:
        """Process poll for BlacklistUtility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        while True:
            await asyncio.sleep(self.refresh_seconds)
            await self.refresh()

    async def stop(self) -> None:
        """Stop blacklist utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._task is not None:
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    async def refresh(self) -> None:
        """Process refresh for BlacklistUtility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        try:
            # Bound the whole snapshot, including all cursor batches.
            async with asyncio.timeout(self.read_timeout_seconds):
                entries = await self.repository.list()
            values, networks = {}, []
            for entry in entries:
                if entry.type == BlacklistType.IP and "/" in entry.value:
                    networks.append((ip_network(entry.value), entry.expires_at))
                else:
                    values[(entry.type, entry.value)] = entry.expires_at
        except Exception as exc:  # noqa: BLE001 - keep the last valid policy on read failure
            increment("blacklist_refresh_failures")
            self._is_stale()
            logger.error(f"Blacklist read failed ({type(exc).__name__}), last success {self.loaded_at}")
            return
        self._values, self._networks = values, networks
        self.loaded_at = datetime.now(UTC)
        self._loaded_monotonic = monotonic()
        self._stale_reported = False
        logger.debug(f"Blacklist refreshed at {self.loaded_at}")

    def is_blocked(self, entry_type: str, value: Any) -> bool:
        """Check whether is blocked.

        Args:
            entry_type (str): Entry type.
            value (Any): Value to process.

        Returns:
            bool: Whether the blocked condition holds.

        Raises:
            None.
        """
        if value is None or value == "":
            return False
        if entry_type == BlacklistType.IP:
            return self._is_ip_blocked(str(value))
        return self._is_listed(entry_type, str(value))

    def _is_ip_blocked(self, value: str) -> bool:
        """Return is ip blocked for BlacklistUtility.

        Args:
            value (str): Value to process.

        Returns:
            bool: Whether the is ip blocked check succeeds.

        Raises:
            None.
        """
        try:
            address = ip_address(value)
        except ValueError:
            return False
        address = getattr(address, "ipv4_mapped", None) or address
        return self._is_listed(BlacklistType.IP, str(address)) or any(
            address in network and self._is_active(expires_at) for network, expires_at in self._networks
        )

    def _is_listed(self, entry_type: str, value: str) -> bool:
        """Return is listed for BlacklistUtility.

        Args:
            entry_type (str): Entry type.
            value (str): Value to process.

        Returns:
            bool: Whether the is listed check succeeds.

        Raises:
            None.
        """
        key = (entry_type, value)
        return key in self._values and self._is_active(self._values[key])

    @staticmethod
    def _is_active(expires_at: datetime | None) -> bool:
        """Return is active for BlacklistUtility.

        Args:
            expires_at (datetime | None): Time the record was expires.

        Returns:
            bool: Whether the is active check succeeds.

        Raises:
            None.
        """
        return expires_at is None or expires_at > datetime.now(UTC)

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
        return "BlacklistUtility"
