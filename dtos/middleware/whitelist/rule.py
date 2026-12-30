"""Represent whitelist rule data exchanged between layers.

Import WhitelistRuleDTO from dtos.middleware.whitelist.rule.

Class:
    WhitelistRuleDTO: Represent whitelist rule data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.whitelist.rule import WhitelistRuleDTO
    >>> from inspect import signature
    >>> 'method' in signature(WhitelistRuleDTO.matches).parameters
    True
"""

import fnmatch

from pydantic import ConfigDict

from dtos.middleware.field import HTTPMethodField
from dtos.middleware.whitelist.condition import WhitelistConditionDTO
from utilities.pydantic import ListField


class WhitelistRuleDTO(WhitelistConditionDTO):
    """Represent whitelist rule data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        paths (tuple[str, ...]): Exact paths, or patterns such as /api/v1/admin/*.
        except_paths (tuple[str, ...]): Paths the rule is not for, even though they match.
        methods (tuple[HTTPMethodField, ...]): HTTP methods the rule is for. Left out, every method.
        entity (str): Name used to identify the component within its layer.

    Methods:
        matches(method, path) (bool): Return matches for WhitelistRuleDTO.

    Example:
        >>> from dtos.middleware.whitelist.rule import WhitelistRuleDTO
        >>> from inspect import signature
        >>> 'method' in signature(WhitelistRuleDTO.matches).parameters
        True
    """

    model_config = ConfigDict(json_schema_extra={"description": "Which callers may use some paths."})

    paths: tuple[str, ...] = ListField.output(
        min_length=1, description="Exact paths, or patterns such as /api/v1/admin/*"
    )
    except_paths: tuple[str, ...] = ListField.output(
        default=(), description="Paths the rule is not for, even though they match"
    )
    methods: tuple[HTTPMethodField, ...] = ListField.output(
        default=(), description="HTTP methods the rule is for. Left out, every method."
    )

    def matches(self, method: str, path: str) -> bool:
        """Return matches for WhitelistRuleDTO.

        Args:
            method (str): HTTP verb for the operation.
            path (str): Location of the target resource.

        Returns:
            bool: Whether the matches check succeeds.

        Raises:
            None.
        """
        path = path.rstrip("/") or "/"
        return (
            (not self.methods or method in self.methods)
            and any(fnmatch.fnmatchcase(path, pattern) for pattern in self.paths)
            and not any(fnmatch.fnmatchcase(path, pattern) for pattern in self.except_paths)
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
        return "WhitelistRuleDTO"
