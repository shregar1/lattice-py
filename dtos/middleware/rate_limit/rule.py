import fnmatch

from pydantic import ConfigDict

from dtos.middleware.field import HTTPMethodField
from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
from dtos.middleware.rate_limit.limit import RateLimitDTO
from utilities.pydantic import DTOField, ListField, StringField


class RateLimitRuleDTO(IRateLimitMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid", frozen=True, json_schema_extra={"description": "A limit that several APIs share."}
    )

    name: str = StringField.output(
        min_length=1,
        description="Requests are counted under this name, so APIs in one rule share the limit",
        examples=["auth"],
    )
    paths: tuple[str, ...] = ListField.output(
        min_length=1, description="Exact paths, or patterns such as /api/v1/auth/*"
    )
    methods: tuple[HTTPMethodField, ...] = ListField.output(
        default=(), description="HTTP methods the rule is for. Left out, every method."
    )
    limit: RateLimitDTO = DTOField.output(description="The limit")
    account_limit: RateLimitDTO | None = DTOField.output(
        default=None, description="Limit for a signed-in account. Left out, the same as the other limit."
    )

    def matches(self, method: str, path: str) -> bool:
        path = path.rstrip("/")
        return (not self.methods or method in self.methods) and any(
            fnmatch.fnmatchcase(path, pattern) for pattern in self.paths
        )

    @property
    def entity(self) -> str:
        return "RateLimitRuleDTO"
