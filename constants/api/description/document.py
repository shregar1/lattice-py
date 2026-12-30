from typing import Final

from constants.api.description.abstraction import IDescriptionAPIConstant
from constants.api.size import DOCUMENT_MAX_BYTES
from dtos.middleware.description import APIDescriptionDTO


class DocumentDescription(IDescriptionAPIConstant):
    DOCUMENT_UPLOAD: Final[APIDescriptionDTO] = APIDescriptionDTO(
        does="Saves one document and records its original filename.",
        use_when="The user wants to add a new document, such as a contract or a report.",
        avoid_when="The document is already saved and only its details have to change.",
        before=(
            f"Supply a new UUID and one multipart file up to {DOCUMENT_MAX_BYTES // (1024 * 1024)} MiB "
            "(PDF, DOCX, RTF or UTF-8 TXT)."
        ),
        result="Metadata for the saved document, including its URN.",
        effects="Creates a document. Reusing its UUID returns a conflict.",
    )

    @property
    def entity(self) -> str:
        return "DocumentDescription"
