"""Define the common interface for utilities.request.

Extend IRequestUtility when adding implementations to utilities.request.

Class:
    IRequestUtility: Define the shared request utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.request.abstraction import IRequestUtility
    >>> IRequestUtility.__name__
    'IRequestUtility'
"""

from utilities.abstraction import IUtility


class IRequestUtility(IUtility):
    """Define the shared request utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.request.abstraction import IRequestUtility
        >>> IRequestUtility.__name__
        'IRequestUtility'
    """
