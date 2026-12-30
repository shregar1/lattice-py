"""Define the common interface for services.repository.

Extend IRepositoryService when adding implementations to services.repository.

Class:
    IRepositoryService: Define the shared repository service contract.

Method:
    None.

Var:
    None.

Example:
    >>> from services.repository.abstraction import IRepositoryService
    >>> IRepositoryService.__name__
    'IRepositoryService'
"""

from services.abstraction import IRequestService


class IRepositoryService(IRequestService):
    """Define the shared repository service contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from services.repository.abstraction import IRepositoryService
        >>> IRepositoryService.__name__
        'IRepositoryService'
    """
