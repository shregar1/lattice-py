"""Define the common interface for utilities.

Extend IUtility when adding implementations to utilities.

Class:
    IUtility: Define the shared utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.abstraction import IUtility
    >>> IUtility.__name__
    'IUtility'
"""

from abstractions.utility import UtilityLayer


class IUtility(UtilityLayer):
    """Define the shared utility contract.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from utilities.abstraction import IUtility
        >>> IUtility.__name__
        'IUtility'
    """

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
