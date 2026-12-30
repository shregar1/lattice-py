"""Provide common behavior for the exception layer.

Import ExceptionLayer from abstractions.exception.

Class:
    ExceptionLayer: Provide common behavior for the exception layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.exception import ExceptionLayer
    >>> from inspect import signature
    >>> 'message' in signature(ExceptionLayer).parameters
    True
"""

from abc import abstractmethod

from abstractions.abstraction import ILayer


class ExceptionLayer(Exception, ILayer):
    """Provide common behavior for the exception layer.

    Attributes:
        message (str): Message associated with the operation.
        key (str): Lookup key for the requested entry.
        code (str): Machine-readable code.
        status_code (int): HTTP status sent to the caller.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.exception import ExceptionLayer
        >>> from inspect import signature
        >>> 'message' in signature(ExceptionLayer).parameters
        True
    """

    def __init__(self, message: str, key: str, code: str, status_code: int) -> None:
        """Initialize ExceptionLayer.

        Args:
            message (str): Message associated with the operation.
            key (str): Lookup key for the requested entry.
            code (str): Machine-readable code.
            status_code (int): HTTP status sent to the caller.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(message)
        self.message = message
        self.key = key
        self.code = code
        self.status_code = status_code

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
