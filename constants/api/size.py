"""Define the supported values for API size.

Import APISize, DOCUMENT_MAX_BYTES from constants.api.size.

Class:
    APISize: Define the supported values for API size.

Method:
    None.

Var:
    DOCUMENT_MAX_BYTES (Any): Named value for document max bytes.

Example:
    >>> from constants.api.size import APISize
    >>> hasattr(APISize, "DOCUMENT_UPLOAD")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant
from dependencies.dto import dto_type
from dtos.middleware.payload import PayloadSizeDTO

DOCUMENT_MAX_BYTES = 25 * 1024 * 1024


class APISize(IAPIConstant):
    """Define the supported values for API size.

    Attributes:
        DOCUMENT_UPLOAD (Final[PayloadSizeDTO]): Named value for document upload.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.size import APISize
        >>> hasattr(APISize, "DOCUMENT_UPLOAD")
        True
    """

    DOCUMENT_UPLOAD: Final[PayloadSizeDTO] = dto_type(PayloadSizeDTO)(
        max_file_bytes=DOCUMENT_MAX_BYTES, min_files=1, max_files=1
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
        return "APISize"
