from typing import Final

from constants.api.abstraction import IAPIConstant


class APIUser(IAPIConstant):
    # The part of a path that says whose API it is, before the resource.
    ADMIN: Final[str] = "admin"

    @property
    def entity(self) -> str:
        return "APIUser"
