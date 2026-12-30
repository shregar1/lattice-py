"""Represent rate limit rule data exchanged between layers.

Import RateLimitRuleDTO from dtos.middleware.rate_limit.rule.

Class:
    RateLimitRuleDTO: Represent rate limit rule data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.rate_limit.rule import RateLimitRuleDTO
    >>> from inspect import signature
    >>> 'method' in signature(RateLimitRuleDTO.matches).parameters
    True
"""

import fnmatch

from pydantic import ConfigDict

from dtos.middleware.field import HTTPMethodField
from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
from dtos.middleware.rate_limit.limit import RateLimitDTO
from utilities.pydantic import DTOField, ListField, StringField


class RateLimitRuleDTO(IRateLimitMiddlewareDTO):
    """Represent rate limit rule data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        name (str): Requests are counted under this name, so APIs in one rule share the limit.
        paths (tuple[str, ...]): Exact paths, or patterns such as /api/v1/auth/*.
        methods (tuple[HTTPMethodField, ...]): HTTP methods the rule is for. Left out, every method.
        limit (RateLimitDTO): The limit.
        account_limit (RateLimitDTO | None): Limit for a signed-in account. Left out, the same as the other limit.
        entity (str): Name used to identify the component within its layer.

    Methods:
        matches(method, path) (bool): Return matches for RateLimitRuleDTO.

    Example:
        >>> from dtos.middleware.rate_limit.rule import RateLimitRuleDTO
        >>> from inspect import signature
        >>> 'method' in signature(RateLimitRuleDTO.matches).parameters
        True
    """

    model_config = ConfigDict(
        extra="forbid", frozen=True, json_schema_extra={"description": "A limit that several APIs share."}
    )

    name: str = StringField.output(
        min_length=1,
        description="Requests are counted under this name, so APIs in one rule share the limit",
        examples=["auth"],
    )
    paths: tuple[str, ...] = ListField.output(
        min_length=1, description="Exact paths, or patterns such as /api/v1/auth/*"
    )
    methods: tuple[HTTPMethodField, ...] = ListField.output(
        default=(), description="HTTP methods the rule is for. Left out, every method."
    )
    limit: RateLimitDTO = DTOField.output(description="The limit")
    account_limit: RateLimitDTO | None = DTOField.output(
        default=None, description="Limit for a signed-in account. Left out, the same as the other limit."
    )

    def matches(self, method: str, path: str) -> bool:
        """Return matches for RateLimitRuleDTO.

        Args:
            method (str): HTTP verb for the operation.
            path (str): Location of the target resource.

        Returns:
            bool: Whether the matches check succeeds.

        Raises:
            None.
        """
        path = path.rstrip("/")
        return (not self.methods or method in self.methods) and any(
            fnmatch.fnmatchcase(path, pattern) for pattern in self.paths
        )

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
        return "RateLimitRuleDTO"
