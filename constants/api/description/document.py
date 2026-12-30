"""Define the supported values for document description.

Import DocumentDescription from constants.api.description.document.

Class:
    DocumentDescription: Define the supported values for document description.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.description.document import DocumentDescription
    >>> hasattr(DocumentDescription, "DOCUMENT_UPLOAD")
    True
"""

from typing import Final

from constants.api.description.abstraction import IDescriptionAPIConstant
from constants.api.size import DOCUMENT_MAX_BYTES
from dependencies.dto import dto_type
from dtos.middleware.description import APIDescriptionDTO


class DocumentDescription(IDescriptionAPIConstant):
    """Define the supported values for document description.

    Attributes:
        DOCUMENT_UPLOAD (Final[APIDescriptionDTO]): Named value for document upload.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.description.document import DocumentDescription
        >>> hasattr(DocumentDescription, "DOCUMENT_UPLOAD")
        True
    """

    DOCUMENT_UPLOAD: Final[APIDescriptionDTO] = dto_type(APIDescriptionDTO)(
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "DocumentDescription"
