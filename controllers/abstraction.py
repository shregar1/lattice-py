"""Define the common interface for controllers.

Extend IController when adding implementations to controllers.

Class:
    IController: Define the shared controller contract.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.abstraction import IController
    >>> IController.__name__
    'IController'
"""

from abstractions.controller import ControllerLayer


class IController(ControllerLayer):
    """Define the shared controller contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from controllers.abstraction import IController
        >>> IController.__name__
        'IController'
    """
