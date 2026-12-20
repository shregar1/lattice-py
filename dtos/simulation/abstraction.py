from pydantic import ConfigDict

from dtos.abstraction import IDTO


class ISimulationDTO(IDTO):
    # model_dump() gives the dict that FastAPI takes, so only ASGI fields are allowed.
    model_config = ConfigDict(extra="forbid", frozen=True)
