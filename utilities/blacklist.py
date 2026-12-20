import asyncio
import time
from datetime import UTC, datetime
from ipaddress import ip_address, ip_network
from typing import Any

from constants.middleware.blacklist import Blacklist, BlacklistType
from startup import logger
from utilities.abstraction import IUtility


# Every block is held in memory, so a request never waits for MongoDB.
class BlacklistUtility(IUtility):
    def __init__(self, refresh_seconds: float = Blacklist.REFRESH_SECONDS, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.refresh_seconds = refresh_seconds
        self.repository: Any = None
        self._indexed = False
        self._tried_at = 0.0
        self._task: asyncio.Task | None = None
        self._values: dict[tuple[str, str], datetime | None] = {}
        self._networks: list[tuple[Any, datetime | None]] = []

    async def start(self, repository: Any) -> None:
        self.repository = repository
        await self.refresh()

    async def refresh(self) -> None:
        self._tried_at = time.monotonic()
        try:
            if not self._indexed:
                await self.repository.create_indexes()
                self._indexed = True
            entries = await self.repository.list()
        except Exception as exc:
            # The blocks read last stay in force until MongoDB is back.
            logger.error("Blacklist could not be read: {}", type(exc).__name__)
            return
        values, networks = {}, []
        for entry in entries:
            if entry.type == BlacklistType.IP and "/" in entry.value:
                networks.append((ip_network(entry.value), entry.expires_at))
            else:
                values[(entry.type, entry.value)] = entry.expires_at
        self._values, self._networks = values, networks

    def is_blocked(self, entry_type: str, value: Any) -> bool:
        self._refresh_when_due()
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

    def _refresh_when_due(self) -> None:
        if self.repository is None or time.monotonic() - self._tried_at < self.refresh_seconds:
            return
        if self._task is None or self._task.done():
            self._task = asyncio.get_running_loop().create_task(self.refresh())

    @property
    def entity(self) -> str:
        return "BlacklistUtility"
