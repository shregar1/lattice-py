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
    def __init__(
        self,
        refresh_seconds: float = Blacklist.REFRESH_SECONDS,
        *args: Any,
        max_stale_seconds: float = 300,
        read_timeout_seconds: float = MongoSetting.TIMEOUT_MS / 1000,
        **kwargs: Any,
    ) -> None:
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
        self.repository = repository
        self.loaded_at = None
        self._loaded_monotonic = None
        self._stale_reported = False
        await self.refresh()
        self._task = asyncio.create_task(self._poll())

    @property
    def ready(self) -> bool:
        return self.repository is None or (self._loaded_monotonic is not None and not self._is_stale())

    def _is_stale(self) -> bool:
        if self._loaded_monotonic is None or monotonic() - self._loaded_monotonic < self.max_stale_seconds:
            return False
        if not self._stale_reported:
            self._stale_reported = True
            increment("blacklist_stale")
            logger.error(f"Blacklist snapshot expired, last success {self.loaded_at}")
        return True

    async def _poll(self) -> None:
        while True:
            await asyncio.sleep(self.refresh_seconds)
            await self.refresh()

    async def stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    async def refresh(self) -> None:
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
        if value is None or value == "":
            return False
        if entry_type == BlacklistType.IP:
            return self._is_ip_blocked(str(value))
        return self._is_listed(entry_type, str(value))

    def _is_ip_blocked(self, value: str) -> bool:
        try:
            address = ip_address(value)
        except ValueError:
            return False
        address = getattr(address, "ipv4_mapped", None) or address
        return self._is_listed(BlacklistType.IP, str(address)) or any(
            address in network and self._is_active(expires_at) for network, expires_at in self._networks
        )

    def _is_listed(self, entry_type: str, value: str) -> bool:
        key = (entry_type, value)
        return key in self._values and self._is_active(self._values[key])

    @staticmethod
    def _is_active(expires_at: datetime | None) -> bool:
        return expires_at is None or expires_at > datetime.now(UTC)

    @property
    def entity(self) -> str:
        return "BlacklistUtility"
