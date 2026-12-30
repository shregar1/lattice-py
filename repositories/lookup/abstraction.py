"""Define the common interface for repositories.lookup.

Extend ILookupRepository when adding implementations to repositories.lookup.

Class:
    ILookupRepository: Define the shared lookup repository contract.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.lookup.abstraction import ILookupRepository
    >>> ILookupRepository.__name__
    'ILookupRepository'
"""

from repositories.abstraction import ISQLRepository


class ILookupRepository(ISQLRepository):
    """Define the shared lookup repository contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from repositories.lookup.abstraction import ILookupRepository
        >>> ILookupRepository.__name__
        'ILookupRepository'
    """
