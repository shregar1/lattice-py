from typing import Final

from constants.abstraction import IConstant


class Page(IConstant):
    DEFAULT_LIMIT: Final[int] = 20
    MAX_LIMIT: Final[int] = 100

    @property
    def entity(self) -> str:
        return "Page"
