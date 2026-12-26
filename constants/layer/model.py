from typing import Final

from constants.layer.abstraction import ILayerConstant


class Model(ILayerConstant):
    # Add each model here. The value is the name itself.
    DOCUMENT: Final[str] = "DOCUMENT"
    BLACKLIST: Final[str] = "BLACKLIST"

    @property
    def entity(self) -> str:
        return type(self).__name__
