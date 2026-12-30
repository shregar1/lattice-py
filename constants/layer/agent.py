from typing import Final

from constants.layer.abstraction import ILayerConstant


class Agent(ILayerConstant):
    DOCUMENT_READER: Final[str] = "DOCUMENT_READER"

    @property
    def entity(self) -> str:
        return type(self).__name__
