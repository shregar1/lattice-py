"""Define the common interface for utilities.crypto.

Extend ICryptoUtility when adding implementations to utilities.crypto.

Class:
    ICryptoUtility: Define the shared crypto utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.crypto.abstraction import ICryptoUtility
    >>> ICryptoUtility.__name__
    'ICryptoUtility'
"""

from utilities.abstraction import IUtility


class ICryptoUtility(IUtility):
    """Define the shared crypto utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.crypto.abstraction import ICryptoUtility
        >>> ICryptoUtility.__name__
        'ICryptoUtility'
    """
