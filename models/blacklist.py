"""Represent the stored fields of a blacklist record.

Import Blacklist from models.blacklist.

Class:
    Blacklist: Represent the stored fields of a blacklist record.

Method:
    None.

Var:
    None.

Example:
    >>> from models.blacklist import Blacklist
    >>> Blacklist.__name__
    'Blacklist'
"""

from datetime import UTC, datetime
from ipaddress import ip_network
from typing import Literal, Self

from pydantic import ConfigDict, Field, field_validator, model_validator

from constants.middleware.blacklist import BlacklistType
from models.abstraction import IModel


# A document of the "blacklist" collection in MongoDB. One document blocks one caller.
class Blacklist(IModel):
    """Represent the stored fields of a blacklist record.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        type (Literal['ip', 'device', 'user', 'tenant']): Type.
        value (str): Value to process.
        reason (str | None): Reason.
        created_by (str | None): Created by.
        created_at (datetime): Time the record was created.
        expires_at (datetime | None): Time the record was expires.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from models.blacklist import Blacklist
        >>> Blacklist.__name__
        'Blacklist'
    """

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
        """Return as utc for Blacklist.

        Args:
            value (datetime | None): Value to process.

        Returns:
            datetime | None: As utc result for Blacklist.

        Raises:
            None.
        """
        return value.replace(tzinfo=UTC) if value and value.tzinfo is None else value

    @model_validator(mode="after")
    def _one_spelling(self) -> Self:
        """Return one spelling for Blacklist.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            ValueError: The value is empty.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "Blacklist"
