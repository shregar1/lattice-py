from typing import Final

from constants.api.abstraction import IAPIConstant


class APIBaseURL(IAPIConstant):
    API: Final[str] = "/api"

    @property
    def entity(self) -> str:
        return "APIBaseURL"
