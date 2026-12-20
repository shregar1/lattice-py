from typing import Final

from constants.api.abstraction import IAPIConstant


class APITag(IAPIConstant):
    DOCUMENT: Final[str] = "DOCUMENT"

    @property
    def entity(self) -> str:
        return "APITag"
