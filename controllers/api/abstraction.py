"""Define the common interface for controllers.api.

Extend IAPIController when adding implementations to controllers.api.

Class:
    IAPIController: Define the shared API controller contract.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.api.abstraction import IAPIController
    >>> IAPIController.__name__
    'IAPIController'
"""

from controllers.abstraction import IController


class IAPIController(IController):
    """Define the shared API controller contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from controllers.api.abstraction import IAPIController
        >>> IAPIController.__name__
        'IAPIController'
    """
