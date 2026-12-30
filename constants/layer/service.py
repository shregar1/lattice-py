"""Define the supported values for service.

Import Service from constants.layer.service.

Class:
    Service: Define the supported values for service.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.service import Service
    >>> hasattr(Service, "STAFF_ACCESS")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Service(ILayerConstant):
    """Define the supported values for service.

    Attributes:
        STAFF_ACCESS (str): Named value for staff access.
        TRANSACTION_LOG (str): Named value for transaction log.
        READINESS (str): Named value for readiness.
        UPLOAD (Final[str]): Named value for upload.
        METADATA (Final[str]): Named value for metadata.
        ANTHROPIC_CLIENT_SERVICE (Final[str]): Named value for anthropic client service.
        HEROGPU_CLIENT_SERVICE (Final[str]): Named value for herogpu client service.
        OPENAI_CLIENT_SERVICE (Final[str]): Named value for openai client service.
        OPENROUTER_CLIENT_SERVICE (Final[str]): Named value for openrouter client service.
        VERCEL_CLIENT_SERVICE (Final[str]): Named value for vercel client service.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.service import Service
        >>> hasattr(Service, "STAFF_ACCESS")
        True
    """

    STAFF_ACCESS = "STAFF_ACCESS"
    TRANSACTION_LOG = "TRANSACTION_LOG"
    READINESS = "READINESS"

    # Add each service here. The value is the name itself.
    UPLOAD: Final[str] = "UPLOAD"
    METADATA: Final[str] = "METADATA"
    ANTHROPIC_CLIENT_SERVICE: Final[str] = "ANTHROPIC_CLIENT_SERVICE"
    HEROGPU_CLIENT_SERVICE: Final[str] = "HEROGPU_CLIENT_SERVICE"
    OPENAI_CLIENT_SERVICE: Final[str] = "OPENAI_CLIENT_SERVICE"
    OPENROUTER_CLIENT_SERVICE: Final[str] = "OPENROUTER_CLIENT_SERVICE"
    VERCEL_CLIENT_SERVICE: Final[str] = "VERCEL_CLIENT_SERVICE"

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
        return type(self).__name__
