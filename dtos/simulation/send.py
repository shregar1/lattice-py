from typing import Annotated, Literal

from pydantic import Field

from dtos.simulation.abstraction import ISimulationDTO
from dtos.simulation.field import Headers


# The status and headers, sent once before the body.
class SendStartDTO(ISimulationDTO):
    type: Literal["http.response.start"] = "http.response.start"
    status: Annotated[int, Field(ge=100, le=599)]
    headers: Headers = Field(default_factory=list)
    trailers: bool = False

    @property
    def entity(self) -> str:
        return "SendStartDTO"


# One part of the response body.
class SendBodyDTO(ISimulationDTO):
    type: Literal["http.response.body"] = "http.response.body"
    body: bytes = b""
    # True when another part follows.
    more_body: bool = False

    @property
    def entity(self) -> str:
        return "SendBodyDTO"


SendDTO = Annotated[
    SendStartDTO | SendBodyDTO,
    Field(discriminator="type"),
]
