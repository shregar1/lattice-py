"""Define send simulation dtos types.

Import SendStartDTO, SendBodyDTO, SendDTO from dtos.simulation.send.

Class:
    SendStartDTO: Represent send start data exchanged between layers.
    SendBodyDTO: Represent send body data exchanged between layers.

Method:
    None.

Var:
    SendDTO (Any): Send DTO.

Example:
    >>> from dtos.simulation.send import SendStartDTO
    >>> 'type' in SendStartDTO.model_fields
    True
"""

from typing import Annotated, Literal

from pydantic import Field

from dtos.simulation.abstraction import ISimulationDTO
from dtos.simulation.field import Headers


# The status and headers, sent once before the body.
class SendStartDTO(ISimulationDTO):
    """Represent send start data exchanged between layers.

    Attributes:
        type (Literal['http.response.start']): Type.
        status (Annotated[int, Field(ge=100, le=599)]): Outcome or current state of the operation.
        headers (Headers): Header values for the exchange.
        trailers (bool): Trailers.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.send import SendStartDTO
        >>> 'type' in SendStartDTO.model_fields
        True
    """

    type: Literal["http.response.start"] = "http.response.start"
    status: Annotated[int, Field(ge=100, le=599)]
    headers: Headers = Field(default_factory=list)
    trailers: bool = False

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
        return "SendStartDTO"


# One part of the response body.
class SendBodyDTO(ISimulationDTO):
    """Represent send body data exchanged between layers.

    Attributes:
        type (Literal['http.response.body']): Type.
        body (bytes): Payload supplied by the caller.
        more_body (bool): More body.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.send import SendBodyDTO
        >>> 'type' in SendBodyDTO.model_fields
        True
    """

    type: Literal["http.response.body"] = "http.response.body"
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
        return "SendBodyDTO"


SendDTO = Annotated[
    SendStartDTO | SendBodyDTO,
    Field(discriminator="type"),
]
