"""Define case simulation dtos types.

Import CaseDTO, CaseResultDTO from dtos.simulation.case.

Class:
    CaseDTO: Represent case data exchanged between layers.
    CaseResultDTO: Represent case result data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.simulation.case import CaseDTO
    >>> 'name' in CaseDTO.model_fields
    True
"""

from typing import Any

from pydantic import Field

from dtos.middleware import APIDTO
from dtos.simulation.abstraction import ISimulationDTO


# One API call and what it should answer. "{name}" in any text is a value an earlier case saved.
class CaseDTO(ISimulationDTO):
    """Represent case data exchanged between layers.

    Attributes:
        name (str): Name that identifies the requested item.
        api (APIDTO): Api.
        path_params (dict[str, Any]): Path params.
        query (dict[str, Any]): Query.
        headers (dict[str, str]): Header values for the exchange.
        body (Any): Payload supplied by the caller.
        files (dict[str, tuple[str, bytes, str]]): Files.
        status (int | None): Outcome or current state of the operation.
        expect (dict[str, Any]): Expect.
        save (dict[str, str]): Save.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.case import CaseDTO
        >>> 'name' in CaseDTO.model_fields
        True
    """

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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "CaseDTO"


class CaseResultDTO(ISimulationDTO):
    """Represent case result data exchanged between layers.

    Attributes:
        journey (str): Journey.
        case (str): Case.
        status (int | None): Outcome or current state of the operation.
        problems (list[str]): Problems.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.case import CaseResultDTO
        >>> 'journey' in CaseResultDTO.model_fields
        True
    """

    journey: str
    case: str
    # None when the call itself failed.
    status: int | None
    problems: list[str] = Field(default_factory=list)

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
        return "CaseResultDTO"
