from inspect import getmembers
from typing import Final

from constants.abstraction import IConstant
from constants.api.definition import APIDefinition
from dtos.middleware.api import APIDTO
from dtos.middleware.whitelist import WhitelistRuleDTO


class Whitelist(IConstant):
    # Every API in APIDefinition that has a whitelist.
    APIS: Final[tuple[APIDTO, ...]] = tuple(
        definition
        for _, definition in getmembers(APIDefinition)
        if isinstance(definition, APIDTO) and definition.whitelist is not None
    )

    # Rules for groups of APIs. The caller has to pass every rule that matches,
    # and the whitelist of the API itself.
    # This one allows two users from the office network, or anyone in one tenant:
    # WhitelistRuleDTO(
    #     paths=("/api/v1/admin/*",),
    #     match="any",
    #     conditions=[
    #         WhitelistConditionDTO(user_ids=["user-urn"], ips=["10.0.0.0/8"], match="all"),
    #         WhitelistConditionDTO(tenant_ids=["tenant-urn"]),
    #     ],
    # ),
    RULES: Final[tuple[WhitelistRuleDTO, ...]] = ()

    @property
    def entity(self) -> str:
        return "Whitelist"
