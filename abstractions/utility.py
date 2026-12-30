"""Provide common behavior for the utility layer.

Import UtilityLayer from abstractions.utility.

Class:
    UtilityLayer: Provide common behavior for the utility layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.utility import UtilityLayer
    >>> UtilityLayer.__name__
    'UtilityLayer'
"""

from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer


class UtilityLayer(ILayer, ABC):
    """Provide common behavior for the utility layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.utility import UtilityLayer
        >>> UtilityLayer.__name__
        'UtilityLayer'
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
