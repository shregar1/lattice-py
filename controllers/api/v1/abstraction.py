"""Define the common interface for controllers.api.v1.

Extend IV1Controller when adding implementations to controllers.api.v1.

Class:
    IV1Controller: Define the shared V1 controller contract.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.api.v1.abstraction import IV1Controller
    >>> IV1Controller.__name__
    'IV1Controller'
"""

from controllers.api.abstraction import IAPIController


class IV1Controller(IAPIController):
    """Define the shared V1 controller contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from controllers.api.v1.abstraction import IV1Controller
        >>> IV1Controller.__name__
        'IV1Controller'
    """
