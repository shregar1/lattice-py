import fnmatch

from pydantic import ConfigDict, Field

from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import HTTPMethodField
from dtos.middleware.rate_limit.limit import RateLimitDTO


class RateLimitRuleDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    # Requests are counted under this name, so APIs in one rule share the limit.
    name: str = Field(min_length=1)
    # Exact paths, or patterns such as "/api/v1/auth/*".
    paths: tuple[str, ...] = Field(min_length=1)
    # Every method when left out.
    methods: tuple[HTTPMethodField, ...] = ()
    limit: RateLimitDTO
    # A different limit for a signed-in account. The same as limit when left out.
    account_limit: RateLimitDTO | None = None

    def matches(self, method: str, path: str) -> bool:
        path = path.rstrip("/")
        return (not self.methods or method in self.methods) and any(
            fnmatch.fnmatchcase(path, pattern) for pattern in self.paths
        )

    @property
    def entity(self) -> str:
        return "RateLimitRuleDTO"
