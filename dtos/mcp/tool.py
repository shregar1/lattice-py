from typing import Any

from pydantic import ConfigDict

from dtos.mcp.abstraction import IMCPDTO
from utilities.pydantic import BooleanField, DictField, StringField


class MCPDTO(IMCPDTO):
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
        return "MCPDTO"
