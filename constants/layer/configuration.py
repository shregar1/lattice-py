from typing import Final

from constants.layer.abstraction import ILayerConstant


class Configuration(ILayerConstant):
    # Add each configuration here. The value is the name itself.
    AGENT: Final[str] = "AGENT"

    @property
    def entity(self) -> str:
        return type(self).__name__
