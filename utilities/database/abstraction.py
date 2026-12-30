"""Define the common interface for utilities.database.

Extend IDatabaseUtility when adding implementations to utilities.database.

Class:
    IDatabaseUtility: Define the shared database utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.database.abstraction import IDatabaseUtility
    >>> IDatabaseUtility.__name__
    'IDatabaseUtility'
"""

from utilities.abstraction import IUtility


class IDatabaseUtility(IUtility):
    """Define the shared database utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.database.abstraction import IDatabaseUtility
        >>> IDatabaseUtility.__name__
        'IDatabaseUtility'
    """
