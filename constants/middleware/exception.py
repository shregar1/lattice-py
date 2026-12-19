from typing import Final

from constants.abstraction import IConstant


class UnhandledException(IConstant):
    KEY: Final[str] = "INTERNAL_SERVER_ERROR"
    MESSAGE: Final[str] = "Something went wrong on our side. Please try again later."

    @property
    def entity(self) -> str:
        return "UnhandledException"
