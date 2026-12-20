from typing import Final

from constants.api.abstraction import IAPIConstant


class APISummary(IAPIConstant):
    DOCUMENT_UPLOAD: Final[str] = "Upload a document"

    @property
    def entity(self) -> str:
        return "APISummary"
