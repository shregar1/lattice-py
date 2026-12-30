from collections.abc import Mapping
from ipaddress import ip_address
from typing import Any, ClassVar, Literal, Self

from pydantic import ConfigDict, IPvAnyNetwork, model_validator

from dtos.middleware.whitelist.abstraction import IWhitelistMiddlewareDTO
from utilities.pydantic import ListField, StringField


class WhitelistConditionDTO(IWhitelistMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "Which callers are allowed. A list left out is not checked."},
    )

    CALLER_FIELDS: ClassVar[tuple[str, ...]] = (
        "user_ids",
        "tenant_ids",
        "user_types",
        "device_ids",
        "ips",
        "origins",
    )

    user_ids: frozenset[str] = ListField.output(default=frozenset(), description="Users that are allowed")
    tenant_ids: frozenset[str] = ListField.output(default=frozenset(), description="Tenants that are allowed")
    user_types: frozenset[str] = ListField.output(
        default=frozenset(), description="Types of user that are allowed"
    )
    device_ids: frozenset[str] = ListField.output(
        default=frozenset(),
        description="Devices that are allowed. The caller sends its own, so never rely on this alone.",
    )
    origins: frozenset[str] = ListField.output(
        default=frozenset(),
        description="Websites that are allowed. The caller sends its own, so never rely on this alone.",
    )
    ips: tuple[IPvAnyNetwork, ...] = ListField.output(
        default=(), description="Addresses or networks that are allowed, such as 10.0.0.0/8"
    )
    conditions: tuple["WhitelistConditionDTO", ...] = ListField.output(
        default=(), description="Conditions inside this one, each with its own match"
    )
    match: Literal["all", "any"] = StringField.output(
        default="all",
        description="Whether everything has to pass, lists and conditions alike, or any one of them",
        examples=["all"],
    )

    @model_validator(mode="after")
    def _has_a_check(self) -> Self:
        if not self.conditions and not any(getattr(self, name) for name in self.CALLER_FIELDS):
            raise ValueError("Add at least one list of allowed callers")
        return self

    def allows(self, caller: Mapping[str, Any]) -> bool:
        checks = [self._listed(name, caller.get(name)) for name in self.CALLER_FIELDS if getattr(self, name)]
        checks += [condition.allows(caller) for condition in self.conditions]
        return all(checks) if self.match == "all" else any(checks)

    def _listed(self, name: str, value: Any) -> bool:
        if value is None:
            return False
        if name != "ips":
            return value in getattr(self, name)
        try:
            address = ip_address(value)
        except ValueError:
            return False
        address = getattr(address, "ipv4_mapped", None) or address
        return any(address in network for network in self.ips)

    @property
    def entity(self) -> str:
        return "WhitelistConditionDTO"
