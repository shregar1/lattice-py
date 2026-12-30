"""Provide common behavior for the constant layer.

Import ConstantLayer from abstractions.constant.

Class:
    ConstantLayer: Provide common behavior for the constant layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.constant import ConstantLayer
    >>> ConstantLayer.__name__
    'ConstantLayer'
"""

from abc import abstractmethod

from abstractions.abstraction import ILayer


class ConstantLayer(ILayer):
    """Provide common behavior for the constant layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.constant import ConstantLayer
        >>> ConstantLayer.__name__
        'ConstantLayer'
    """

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
