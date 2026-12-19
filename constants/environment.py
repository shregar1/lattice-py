from typing import Final

from constants.abstraction import IConstant


class Environment(IConstant):
    DEVELOPMENT: Final[str] = "DEVELOPMENT"
    STAGING: Final[str] = "STAGING"
    PRODUCTION: Final[str] = "PRODUCTION"
    TESTING: Final[str] = "TESTING"

    @property
    def entity(self) -> str:
        return "Environment"
