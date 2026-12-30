from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant
from dtos.middleware.rate_limit import RateLimitDTO, RateLimitRuleDTO


class RateLimit(IMiddlewareConstant):
    GLOBAL: Final[RateLimitDTO] = RateLimitDTO(requests=100, window_seconds=60)
    # Callers remembered in this process when Redis is not used.
    MAX_BUCKETS: Final[int] = 8192
    REDIS_TIMEOUT_SECONDS: Final[float] = 0.15
    MESSAGE: Final[str] = "Too many requests. Try again later."

    # Extra limits for single APIs, on top of the global one. Every rule that matches applies.
    # RateLimitRuleDTO(
    #     name="login",
    #     methods=("POST",),
    #     paths=("/api/v1/auth/*",),
    #     limit=RateLimitDTO(requests=5, window_seconds=60),
    # ),
    RULES: Final[tuple[RateLimitRuleDTO, ...]] = ()

    @property
    def entity(self) -> str:
        return "RateLimit"
