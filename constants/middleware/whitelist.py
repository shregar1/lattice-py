"""Define the supported values for whitelist.

Import Whitelist from constants.middleware.whitelist.

Class:
    Whitelist: Define the supported values for whitelist.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.whitelist import Whitelist
    >>> hasattr(Whitelist, "APIS")
    True
"""

from typing import Final

from constants.api.definition import APIS as DEFINITIONS
from constants.middleware.abstraction import IMiddlewareConstant
from dtos.middleware.api import APIDTO
from dtos.middleware.whitelist import WhitelistRuleDTO


class Whitelist(IMiddlewareConstant):
    # Every API in APIDefinition that has a whitelist.
    """Define the supported values for whitelist.

    Attributes:
        APIS (Final[tuple[APIDTO, ...]]): Named value for apis.
        RULES (Final[tuple[WhitelistRuleDTO, ...]]): Named value for rules.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.whitelist import Whitelist
        >>> hasattr(Whitelist, "APIS")
        True
    """

    APIS: Final[tuple[APIDTO, ...]] = tuple(
        definition for definition in DEFINITIONS if definition.whitelist is not None
    )

    # Rules for groups of APIs. The caller has to pass every rule that matches,
    # and the whitelist of the API itself.
    # This one allows two users from the office network, or anyone in one tenant:
    # dto_type(WhitelistRuleDTO)(
    #     paths=("/api/v1/admin/*",),
    #     match="any",
    #     conditions=[
    #         dto_type(WhitelistConditionDTO)(user_ids=["user-urn"], ips=["10.0.0.0/8"], match="all"),
    #         dto_type(WhitelistConditionDTO)(tenant_ids=["tenant-urn"]),
    #     ],
    # ),
    RULES: Final[tuple[WhitelistRuleDTO, ...]] = ()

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
        return "Whitelist"
