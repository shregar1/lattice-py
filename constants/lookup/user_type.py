from typing import Final

from constants.lookup.abstraction import ILookupConstant


class UserType(ILookupConstant):
    ADMIN: Final[str] = "ADMIN"

    @property
    def entity(self) -> str:
        return "UserType"
