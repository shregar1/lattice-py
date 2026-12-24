from typing import Final

from constants.abstraction import IConstant


# How long a list in a request may be, unless its field names its own limit.
class RequestList(IConstant):
    MAX_ITEMS: Final[int] = 100

    @property
    def entity(self) -> str:
        return "RequestList"
