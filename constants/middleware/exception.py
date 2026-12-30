from typing import Final

from constants.exception.key import ExceptionKey
from constants.middleware.abstraction import IMiddlewareConstant


class UnhandledException(IMiddlewareConstant):
    KEY: Final[str] = ExceptionKey.INTERNAL_SERVER_ERROR
    MESSAGE: Final[str] = "Something went wrong on our side. Please try again later."

    @property
    def entity(self) -> str:
        return "UnhandledException"
