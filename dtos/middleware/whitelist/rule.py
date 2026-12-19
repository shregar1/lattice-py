import fnmatch
from collections.abc import Mapping
from ipaddress import ip_address
from typing import Any, ClassVar, Literal, Self

from pydantic import ConfigDict, Field, IPvAnyNetwork, model_validator

from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import HTTPMethodField


class WhitelistRuleDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    CALLER_FIELDS: ClassVar[tuple[str, ...]] = (
        "user_ids",
        "tenant_ids",
        "user_types",
        "device_ids",
        "ips",
        "origins",
    )

    # Exact paths, or patterns such as "/api/v1/admin/*".
    paths: tuple[str, ...] = Field(min_length=1)
    except_paths: tuple[str, ...] = ()
    # Every method when left out.
    methods: tuple[HTTPMethodField, ...] = ()

    # A list left out is not checked.
    user_ids: frozenset[str] = frozenset()
    tenant_ids: frozenset[str] = frozenset()
    user_types: frozenset[str] = frozenset()
    # The caller sends its own device id and origin, so never rely on these alone.
    device_ids: frozenset[str] = frozenset()
    origins: frozenset[str] = frozenset()
    # Single addresses or networks, such as "10.0.0.0/8".
    ips: tuple[IPvAnyNetwork, ...] = ()
    # Whether the caller has to be on all of the lists above, or on any one of them.
    match: Literal["all", "any"] = "all"

    @model_validator(mode="after")
    def _has_a_list(self) -> Self:
        if not any(getattr(self, name) for name in self.CALLER_FIELDS):
            raise ValueError("Add at least one list of allowed callers")
        return self

    def matches(self, method: str, path: str) -> bool:
        path = path.rstrip("/") or "/"
        return (
            (not self.methods or method in self.methods)
            and any(fnmatch.fnmatchcase(path, pattern) for pattern in self.paths)
            and not any(fnmatch.fnmatchcase(path, pattern) for pattern in self.except_paths)
        )

    def allows(self, caller: Mapping[str, Any]) -> bool:
        checks = [self._listed(name, caller.get(name)) for name in self.CALLER_FIELDS if getattr(self, name)]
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
        return "WhitelistRuleDTO"
