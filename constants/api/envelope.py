"""Define the supported values for API response field.

Import APIResponseField from constants.api.envelope.

Class:
    APIResponseField: Define the supported values for API response field.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.envelope import APIResponseField
    >>> hasattr(APIResponseField, "TRANSACTION_URN")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResponseField(IAPIConstant):
    """Define the supported values for API response field.

    Attributes:
        TRANSACTION_URN (Final[str]): Named value for transaction urn.
        REFERENCE_URN (Final[str]): Named value for reference urn.
        STATUS (Final[str]): Named value for status.
        RESPONSE_MESSAGE (Final[str]): Named value for response message.
        RESPONSE_KEY (Final[str]): Named value for response key.
        DATA (Final[str]): Named value for data.
        ERRORS (Final[str]): Named value for errors.
        TIMESTAMP (Final[str]): Named value for timestamp.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.envelope import APIResponseField
        >>> hasattr(APIResponseField, "TRANSACTION_URN")
        True
    """

    TRANSACTION_URN: Final[str] = "transactionUrn"
    REFERENCE_URN: Final[str] = "referenceUrn"
    STATUS: Final[str] = "status"
    RESPONSE_MESSAGE: Final[str] = "responseMessage"
    RESPONSE_KEY: Final[str] = "responseKey"
    DATA: Final[str] = "data"
    ERRORS: Final[str] = "errors"
    TIMESTAMP: Final[str] = "timestamp"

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
        return "APIResponseField"
