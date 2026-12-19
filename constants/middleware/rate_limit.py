from typing import Final

from constants.abstraction import IConstant


class RateLimit(IConstant):
    LIMIT: Final[int] = 100
    WINDOW_SECONDS: Final[int] = 60
    # Callers remembered in this process when Redis is not used.
    MAX_BUCKETS: Final[int] = 8192
    REDIS_TIMEOUT_SECONDS: Final[float] = 0.15
    MESSAGE: Final[str] = "Too many requests. Try again later."

    # Extra limits for single APIs, as (requests, seconds): {"/api/v1/auth/*": (5, 60)}.
    RULES: Final[dict[str, tuple[int, float]]] = {}

    @property
    def entity(self) -> str:
        return "RateLimit"
