"""Define the common interface for controllers.health.

Extend IHealthController when adding implementations to controllers.health.

Class:
    IHealthController: Define the shared health controller contract.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.health.abstraction import IHealthController
    >>> IHealthController.__name__
    'IHealthController'
"""

from controllers.abstraction import IController


class IHealthController(IController):
    """Define the shared health controller contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from controllers.health.abstraction import IHealthController
        >>> IHealthController.__name__
        'IHealthController'
    """
