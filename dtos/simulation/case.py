from typing import Any

from pydantic import Field

from dtos.middleware import APIDTO
from dtos.simulation.abstraction import ISimulationDTO


# One API call and what it should answer. "{name}" in any text is a value an earlier case saved.
class CaseDTO(ISimulationDTO):
    name: str
    api: APIDTO
    path_params: dict[str, Any] = Field(default_factory=dict)
    query: dict[str, Any] = Field(default_factory=dict)
    headers: dict[str, str] = Field(default_factory=dict)
    body: Any = None
    files: dict[str, tuple[str, bytes, str]] = Field(default_factory=dict)
    # Left out, it is the status in the API's definition.
    status: int | None = None
    # A path in the response and its value: {"data.status": "DRAFT"}
    expect: dict[str, Any] = Field(default_factory=dict)
    # A name for later cases and the path in the response to read it from: {"job": "data.urn"}
    save: dict[str, str] = Field(default_factory=dict)

    @property
    def entity(self) -> str:
        return "CaseDTO"


class CaseResultDTO(ISimulationDTO):
    journey: str
    case: str
    # None when the call itself failed.
    status: int | None
    problems: list[str] = Field(default_factory=list)

    @property
    def entity(self) -> str:
        return "CaseResultDTO"
