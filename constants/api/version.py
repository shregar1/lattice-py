from typing import Final

from constants.api.abstraction import IAPIConstant


class APIVersion(IAPIConstant):
    V1: Final[str] = "v1"

    @property
    def entity(self) -> str:
        return "APIVersion"
