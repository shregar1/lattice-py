"""Define the common interface for utilities.cache.

Extend ICacheUtility when adding implementations to utilities.cache.

Class:
    ICacheUtility: Define the shared cache utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.cache.abstraction import ICacheUtility
    >>> ICacheUtility.__name__
    'ICacheUtility'
"""

from utilities.abstraction import IUtility


class ICacheUtility(IUtility):
    """Define the shared cache utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.cache.abstraction import ICacheUtility
        >>> ICacheUtility.__name__
        'ICacheUtility'
    """
