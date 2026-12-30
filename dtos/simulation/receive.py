"""Define receive simulation dtos types.

Import ReceiveRequestDTO, ReceiveDisconnectDTO, ReceiveDTO from dtos.simulation.receive.

Class:
    ReceiveRequestDTO: Represent receive request data exchanged between layers.
    ReceiveDisconnectDTO: Represent receive disconnect data exchanged between layers.

Method:
    None.

Var:
    ReceiveDTO (Any): Receive DTO.

Example:
    >>> from dtos.simulation.receive import ReceiveRequestDTO
    >>> 'type' in ReceiveRequestDTO.model_fields
    True
"""

from typing import Annotated, Literal

from pydantic import Field

from dtos.simulation.abstraction import ISimulationDTO


# One part of the request body.
class ReceiveRequestDTO(ISimulationDTO):
    """Represent receive request data exchanged between layers.

    Attributes:
        type (Literal['http.request']): Type.
        body (bytes): Payload supplied by the caller.
        more_body (bool): More body.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.receive import ReceiveRequestDTO
        >>> 'type' in ReceiveRequestDTO.model_fields
        True
    """

    type: Literal["http.request"] = "http.request"
    body: bytes = b""
    # True when another part follows.
    more_body: bool = False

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
        return "ReceiveRequestDTO"


# The caller has gone.
class ReceiveDisconnectDTO(ISimulationDTO):
    """Represent receive disconnect data exchanged between layers.

    Attributes:
        type (Literal['http.disconnect']): Type.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.receive import ReceiveDisconnectDTO
        >>> 'type' in ReceiveDisconnectDTO.model_fields
        True
    """

    type: Literal["http.disconnect"] = "http.disconnect"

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
        return "ReceiveDisconnectDTO"


ReceiveDTO = Annotated[
    ReceiveRequestDTO | ReceiveDisconnectDTO,
    Field(discriminator="type"),
]
