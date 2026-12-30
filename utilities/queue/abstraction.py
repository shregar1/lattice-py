"""Define the common interface for utilities.queue.

Extend IQueueUtility when adding implementations to utilities.queue.

Class:
    IQueueUtility: Define the shared queue utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.queue.abstraction import IQueueUtility
    >>> IQueueUtility.__name__
    'IQueueUtility'
"""

from utilities.abstraction import IUtility


class IQueueUtility(IUtility):
    """Define the shared queue utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.queue.abstraction import IQueueUtility
        >>> IQueueUtility.__name__
        'IQueueUtility'
    """
