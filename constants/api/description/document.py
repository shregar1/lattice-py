from typing import Final

from constants.api.abstraction import IAPIConstant
from dtos.middleware.description import APIDescriptionDTO


class DocumentDescription(IAPIConstant):
    DOCUMENT_UPLOAD: Final[APIDescriptionDTO] = APIDescriptionDTO(
        does="Uploads one document file and saves it under the name the caller gives.",
        use_when="The user wants to add a new document, such as a contract or a report.",
        avoid_when="The document is already saved and only its details have to change.",
        before="The file has to be within the size limit of this API.",
        result="The saved document with its URN, which other document APIs take.",
        effects="Creates a document. Repeating the call saves the file a second time.",
    )

    @property
    def entity(self) -> str:
        return "DocumentDescription"
