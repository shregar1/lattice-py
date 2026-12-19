from typing import Final

from constants.abstraction import IConstant
from dtos.middleware.whitelist import WhitelistRuleDTO


class Whitelist(IConstant):
    # Callers allowed on single APIs. Nothing is restricted while this is empty.
    # When several rules match an API, the caller has to pass every one of them.
    # WhitelistRuleDTO(
    #     paths=("/api/v1/admin/*",),
    #     user_ids=["user-urn"],
    #     ips=["10.0.0.0/8"],
    #     match="all",
    # ),
    RULES: Final[tuple[WhitelistRuleDTO, ...]] = ()

    @property
    def entity(self) -> str:
        return "Whitelist"
