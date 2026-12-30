"""Define the supported values for API summary.

Import APISummary from constants.api.summary.

Class:
    APISummary: Define the supported values for API summary.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.summary import APISummary
    >>> hasattr(APISummary, "DOCUMENT_UPLOAD")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APISummary(IAPIConstant):
    """Define the supported values for API summary.

    Attributes:
        DOCUMENT_UPLOAD (Final[str]): Named value for document upload.
        DOCUMENT_METADATA (Final[str]): Named value for document metadata.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.summary import APISummary
        >>> hasattr(APISummary, "DOCUMENT_UPLOAD")
        True
    """

    DOCUMENT_UPLOAD: Final[str] = "Upload a document"
    DOCUMENT_METADATA: Final[str] = "Read document metadata"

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
        return "APISummary"
