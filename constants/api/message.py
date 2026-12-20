from typing import Final

from constants.api.abstraction import IAPIConstant


class APIMessage(IAPIConstant):
    DOCUMENT_UPLOADED: Final[str] = "Document uploaded"

    @property
    def entity(self) -> str:
        return "APIMessage"
