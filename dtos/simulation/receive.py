from typing import Annotated, Literal

from pydantic import Field

from dtos.simulation.abstraction import ISimulationDTO


# One part of the request body.
class ReceiveRequestDTO(ISimulationDTO):
    type: Literal["http.request"] = "http.request"
    body: bytes = b""
    # True when another part follows.
    more_body: bool = False

    @property
    def entity(self) -> str:
        return "ReceiveRequestDTO"


# The caller has gone.
class ReceiveDisconnectDTO(ISimulationDTO):
    type: Literal["http.disconnect"] = "http.disconnect"

    @property
    def entity(self) -> str:
        return "ReceiveDisconnectDTO"


ReceiveDTO = Annotated[
    ReceiveRequestDTO | ReceiveDisconnectDTO,
    Field(discriminator="type"),
]
