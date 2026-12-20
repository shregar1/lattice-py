from typing import Final

from constants.api.abstraction import IAPIConstant


class APIStatus(IAPIConstant):
    SUCCESS: Final[str] = "SUCCESS"
    FAILED: Final[str] = "FAILED"

    @property
    def entity(self) -> str:
        return "APIStatus"
