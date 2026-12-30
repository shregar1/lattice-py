"""Define the common interface for utilities.performance.

Extend IPerformanceUtility when adding implementations to utilities.performance.

Class:
    IPerformanceUtility: Define the shared performance utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.performance.abstraction import IPerformanceUtility
    >>> IPerformanceUtility.__name__
    'IPerformanceUtility'
"""

from utilities.abstraction import IUtility


class IPerformanceUtility(IUtility):
    """Define the shared performance utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.performance.abstraction import IPerformanceUtility
        >>> IPerformanceUtility.__name__
        'IPerformanceUtility'
    """
