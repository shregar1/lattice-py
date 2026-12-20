from typing import Final

from constants.layer.abstraction import ILayerConstant


class Repository(ILayerConstant):
    # Add each repository here. The value is the name itself.
    BLACKLIST: Final[str] = "BLACKLIST"

    @property
    def entity(self) -> str:
        return type(self).__name__
