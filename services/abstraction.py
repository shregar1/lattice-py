"""Define the common interface for services.

Extend IService when adding implementations to services.

Class:
    IService: Common interface for services.
    IRequestService: Define the shared request service contract.

Method:
    None.

Var:
    None.

Example:
    >>> from services.abstraction import IService
    >>> IService.__name__
    'IService'
"""

from abstractions.service import RequestServiceLayer, ServiceLayer


class IService(ServiceLayer):
    """Common interface for services.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from services.abstraction import IService
        >>> IService.__name__
        'IService'
    """


class IRequestService(RequestServiceLayer, IService):
    """Define the shared request service contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from services.abstraction import IRequestService
        >>> IRequestService.__name__
        'IRequestService'
    """
