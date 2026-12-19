from pydantic import ConfigDict, Field

from dtos.middleware.abstraction import IMiddlewareDTO


class RateLimitDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    requests: int = Field(ge=0)
    window_seconds: float = Field(gt=0)

    @property
    def entity(self) -> str:
        return "RateLimitDTO"
