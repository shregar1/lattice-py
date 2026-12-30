"""Define the common interface for dtos.simulation.

Extend ISimulationDTO when adding implementations to dtos.simulation.

Class:
    ISimulationDTO: Define the shared simulation DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.simulation.abstraction import ISimulationDTO
    >>> isinstance(ISimulationDTO.model_config, dict)
    True
"""

from pydantic import ConfigDict

from dtos.abstraction import IDTO


class ISimulationDTO(IDTO):
    # model_dump() gives the dict that FastAPI takes, so only ASGI fields are allowed.
    """Define the shared simulation DTO contract.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.abstraction import ISimulationDTO
        >>> isinstance(ISimulationDTO.model_config, dict)
        True
    """

    model_config = ConfigDict(extra="forbid", frozen=True)
