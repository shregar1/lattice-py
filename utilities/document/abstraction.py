"""Define the common interface for utilities.document.

Extend IDocumentUtility when adding implementations to utilities.document.

Class:
    IDocumentUtility: Define the shared document utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.document.abstraction import IDocumentUtility
    >>> IDocumentUtility.__name__
    'IDocumentUtility'
"""

from utilities.abstraction import IUtility


class IDocumentUtility(IUtility):
    """Define the shared document utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.document.abstraction import IDocumentUtility
        >>> IDocumentUtility.__name__
        'IDocumentUtility'
    """
