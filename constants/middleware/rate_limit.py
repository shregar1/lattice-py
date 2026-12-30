"""Define the supported values for rate limit.

Import RateLimit from constants.middleware.rate_limit.

Class:
    RateLimit: Define the supported values for rate limit.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.rate_limit import RateLimit
    >>> hasattr(RateLimit, "GLOBAL")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant
from dependencies.dto import dto_type
from dtos.middleware.rate_limit import RateLimitDTO, RateLimitRuleDTO


class RateLimit(IMiddlewareConstant):
    """Define the supported values for rate limit.

    Attributes:
        GLOBAL (Final[RateLimitDTO]): Named value for global.
        MAX_BUCKETS (Final[int]): Named value for max buckets.
        REDIS_TIMEOUT_SECONDS (Final[float]): Named value for redis timeout seconds.
        MESSAGE (Final[str]): Named value for message.
        RULES (Final[tuple[RateLimitRuleDTO, ...]]): Named value for rules.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.rate_limit import RateLimit
        >>> hasattr(RateLimit, "GLOBAL")
        True
    """

    GLOBAL: Final[RateLimitDTO] = dto_type(RateLimitDTO)(requests=100, window_seconds=60)
    # Callers remembered in this process when Redis is not used.
    MAX_BUCKETS: Final[int] = 8192
    REDIS_TIMEOUT_SECONDS: Final[float] = 0.15
    MESSAGE: Final[str] = "Too many requests. Try again later."

    # Extra limits for single APIs, on top of the global one. Every rule that matches applies.
    # dto_type(RateLimitRuleDTO)(
    #     name="login",
    #     methods=("POST",),
    #     paths=("/api/v1/auth/*",),
    #     limit=dto_type(RateLimitDTO)(requests=5, window_seconds=60),
    # ),
    RULES: Final[tuple[RateLimitRuleDTO, ...]] = ()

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
        return "RateLimit"
