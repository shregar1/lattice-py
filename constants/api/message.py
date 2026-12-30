"""Define the supported values for API message.

Import APIMessage from constants.api.message.

Class:
    APIMessage: Define the supported values for API message.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.message import APIMessage
    >>> hasattr(APIMessage, "DOCUMENT_UPLOADED")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIMessage(IAPIConstant):
    """Define the supported values for API message.

    Attributes:
        DOCUMENT_UPLOADED (Final[str]): Named value for document uploaded.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.message import APIMessage
        >>> hasattr(APIMessage, "DOCUMENT_UPLOADED")
        True
    """

    DOCUMENT_UPLOADED: Final[str] = "Document uploaded"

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
        return "APIMessage"
