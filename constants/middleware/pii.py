"""Define the supported values for PII redaction.

Import PIIRedaction from constants.middleware.pii.

Class:
    PIIRedaction: Define the supported values for PII redaction.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.pii import PIIRedaction
    >>> hasattr(PIIRedaction, "REPLACEMENT")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class PIIRedaction(IMiddlewareConstant):
    """Define the supported values for PII redaction.

    Attributes:
        REPLACEMENT (Final[str]): Named value for replacement.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.pii import PIIRedaction
        >>> hasattr(PIIRedaction, "REPLACEMENT")
        True
    """

    REPLACEMENT: Final[str] = "[REDACTED_PII]"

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
        return "PIIRedaction"
