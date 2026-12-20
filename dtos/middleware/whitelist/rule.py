import fnmatch

from pydantic import ConfigDict

from dtos.middleware.field import HTTPMethodField
from dtos.middleware.whitelist.condition import WhitelistConditionDTO
from utilities.pydantic import ListField


class WhitelistRuleDTO(WhitelistConditionDTO):
    model_config = ConfigDict(json_schema_extra={"description": "Which callers may use some paths."})

    paths: tuple[str, ...] = ListField.output(
        min_length=1, description="Exact paths, or patterns such as /api/v1/admin/*"
    )
    except_paths: tuple[str, ...] = ListField.output(
        default=(), description="Paths the rule is not for, even though they match"
    )
    methods: tuple[HTTPMethodField, ...] = ListField.output(
        default=(), description="HTTP methods the rule is for. Left out, every method."
    )

    def matches(self, method: str, path: str) -> bool:
        path = path.rstrip("/") or "/"
        return (
            (not self.methods or method in self.methods)
            and any(fnmatch.fnmatchcase(path, pattern) for pattern in self.paths)
            and not any(fnmatch.fnmatchcase(path, pattern) for pattern in self.except_paths)
        )

    @property
    def entity(self) -> str:
        return "WhitelistRuleDTO"
