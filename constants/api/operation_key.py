"""Define the supported values for API operation key.

Import APIOperationKey from constants.api.operation_key.

Class:
    APIOperationKey: Define the supported values for API operation key.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.operation_key import APIOperationKey
    >>> hasattr(APIOperationKey, "DOCUMENT_UPLOAD")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIOperationKey(IAPIConstant):
    # The OpenAPI operation id of each API, under its name in APIDefinition.
    """Define the supported values for API operation key.

    Attributes:
        DOCUMENT_UPLOAD (Final[str]): Named value for document upload.
        DOCUMENT_METADATA (Final[str]): Named value for document metadata.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.operation_key import APIOperationKey
        >>> hasattr(APIOperationKey, "DOCUMENT_UPLOAD")
        True
    """

    DOCUMENT_UPLOAD: Final[str] = "document_upload"
    DOCUMENT_METADATA: Final[str] = "document_metadata"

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
        return "APIOperationKey"
