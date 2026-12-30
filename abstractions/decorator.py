"""Provide common behavior for the decorator layer.

Import DecoratorLayer from abstractions.decorator.

Class:
    DecoratorLayer: Provide common behavior for the decorator layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.decorator import DecoratorLayer
    >>> DecoratorLayer.__name__
    'DecoratorLayer'
"""

from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer


class DecoratorLayer(ILayer, ABC):
    """Provide common behavior for the decorator layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.decorator import DecoratorLayer
        >>> DecoratorLayer.__name__
        'DecoratorLayer'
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
