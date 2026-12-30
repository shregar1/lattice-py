from pydantic import ConfigDict

from dtos.middleware.abstraction import IMiddlewareDTO
from utilities.pydantic import CountField, FloatField


class RateLimitDTO(IMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "How many requests are allowed in how much time."},
    )

    requests: int = CountField.output(ge=0, description="Most requests in one window")
    window_seconds: float = FloatField.output(
        gt=0, description="Length of the window, in seconds", examples=[60]
    )

    @property
    def entity(self) -> str:
        return "RateLimitDTO"
