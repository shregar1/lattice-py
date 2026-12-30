"""Report a unhandled failure.

Import UnhandledException from constants.middleware.exception.

Class:
    UnhandledException: Report a unhandled failure.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.exception import UnhandledException
    >>> hasattr(UnhandledException, "KEY")
    True
"""

from typing import Final

from constants.exception.key import ExceptionKey
from constants.middleware.abstraction import IMiddlewareConstant


class UnhandledException(IMiddlewareConstant):
    """Report a unhandled failure.

    Attributes:
        KEY (Final[str]): Named value for key.
        MESSAGE (Final[str]): Named value for message.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.exception import UnhandledException
        >>> hasattr(UnhandledException, "KEY")
        True
    """

    KEY: Final[str] = ExceptionKey.INTERNAL_SERVER_ERROR
    MESSAGE: Final[str] = "Something went wrong on our side. Please try again later."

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
        return "UnhandledException"
