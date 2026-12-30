"""Define the common interface for decorators.

Extend IDecorator when adding implementations to decorators.

Class:
    IDecorator: Define the shared decorator contract.

Method:
    None.

Var:
    None.

Example:
    >>> from decorators.abstraction import IDecorator
    >>> IDecorator.__name__
    'IDecorator'
"""

from abstractions.decorator import DecoratorLayer


class IDecorator(DecoratorLayer):
    """Define the shared decorator contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from decorators.abstraction import IDecorator
        >>> IDecorator.__name__
        'IDecorator'
    """
