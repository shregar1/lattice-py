import fnmatch

from pydantic import Field

from dtos.middleware.field import HTTPMethodField
from dtos.middleware.whitelist.condition import WhitelistConditionDTO


class WhitelistRuleDTO(WhitelistConditionDTO):
    # Exact paths, or patterns such as "/api/v1/admin/*".
    paths: tuple[str, ...] = Field(min_length=1)
    except_paths: tuple[str, ...] = ()
    # Every method when left out.
    methods: tuple[HTTPMethodField, ...] = ()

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
