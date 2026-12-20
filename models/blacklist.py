from datetime import UTC, datetime
from ipaddress import ip_network
from typing import Literal, Self

from pydantic import ConfigDict, Field, field_validator, model_validator

from constants.middleware.blacklist import BlacklistType
from models.abstraction import IModel


# A document of the "blacklist" collection in MongoDB. One document blocks one caller.
class Blacklist(IModel):
    model_config = ConfigDict(extra="ignore", validate_assignment=False)

    type: Literal["ip", "device", "user", "tenant"]
    # An address or a network, a device id, a user URN or a tenant URN.
    value: str = Field(min_length=1)
    reason: str | None = None
    created_by: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    # MongoDB deletes the document after this time. Blocked for good when left out.
    expires_at: datetime | None = None

    @field_validator("created_at", "expires_at")
    @classmethod
    def _as_utc(cls, value: datetime | None) -> datetime | None:
        return value.replace(tzinfo=UTC) if value and value.tzinfo is None else value

    @model_validator(mode="after")
    def _one_spelling(self) -> Self:
        self.value = self.value.strip()
        if not self.value:
            raise ValueError("The value is empty")
        if self.type == BlacklistType.IP:
            network = ip_network(self.value)
            single = network.prefixlen == network.max_prefixlen
            self.value = str(network.network_address if single else network)
        return self

    @property
    def entity(self) -> str:
        return "Blacklist"
