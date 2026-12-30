"""Define the common interface for utilities.security.

Extend ISecurityUtility when adding implementations to utilities.security.

Class:
    ISecurityUtility: Define the shared security utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.abstraction import ISecurityUtility
    >>> ISecurityUtility.__name__
    'ISecurityUtility'
"""

from utilities.abstraction import IUtility


class ISecurityUtility(IUtility):
    """Define the shared security utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.security.abstraction import ISecurityUtility
        >>> ISecurityUtility.__name__
        'ISecurityUtility'
    """
