"""Define the supported values for model.

Import Model from constants.layer.model.

Class:
    Model: Define the supported values for model.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.model import Model
    >>> hasattr(Model, "TRANSACTION_LOG")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Model(ILayerConstant):
    """Define the supported values for model.

    Attributes:
        TRANSACTION_LOG (str): Named value for transaction log.
        STAFF_ACCESS_LOG (str): Named value for staff access log.
        DOCUMENT (Final[str]): Named value for document.
        BLACKLIST (Final[str]): Named value for blacklist.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.model import Model
        >>> hasattr(Model, "TRANSACTION_LOG")
        True
    """

    TRANSACTION_LOG = "TRANSACTION_LOG"
    STAFF_ACCESS_LOG = "STAFF_ACCESS_LOG"

    # Add each model here. The value is the name itself.
    DOCUMENT: Final[str] = "DOCUMENT"
    BLACKLIST: Final[str] = "BLACKLIST"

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
