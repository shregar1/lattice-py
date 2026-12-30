"""Represent MCP data exchanged between layers.

Import MCPDTO from dtos.mcp.tool.

Class:
    MCPDTO: Represent MCP data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.mcp.tool import MCPDTO
    >>> 'name' in MCPDTO.model_fields
    True
"""

from typing import Any

from pydantic import ConfigDict

from dtos.mcp.abstraction import IMCPDTO
from utilities.pydantic import BooleanField, DictField, StringField


class MCPDTO(IMCPDTO):
    """Represent MCP data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        name (str): Tool operation identifier.
        title (str): Tool display name.
        description (str): When to use this tool.
        input_schema (dict[str, Any]): JSON Schema for tool arguments.
        read_only_hint (bool): Whether the tool only reads data.
        destructive_hint (bool): Whether the tool deletes data.
        idempotent_hint (bool): Whether the tool can be repeated safely.
        open_world_hint (bool): Whether the tool reaches external systems.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.mcp.tool import MCPDTO
        >>> 'name' in MCPDTO.model_fields
        True
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = StringField.output(description="Tool operation identifier")
    title: str = StringField.output(description="Tool display name")
    description: str = StringField.output(description="When to use this tool")
    input_schema: dict[str, Any] = DictField.output(description="JSON Schema for tool arguments")
    read_only_hint: bool = BooleanField.output(description="Whether the tool only reads data")
    destructive_hint: bool = BooleanField.output(description="Whether the tool deletes data")
    idempotent_hint: bool = BooleanField.output(description="Whether the tool can be repeated safely")
    open_world_hint: bool = BooleanField.output(description="Whether the tool reaches external systems")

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
        return "MCPDTO"
