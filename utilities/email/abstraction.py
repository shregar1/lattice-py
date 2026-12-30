"""Define the common interface for utilities.email.

Extend IEmailUtility when adding implementations to utilities.email.

Class:
    IEmailUtility: Define the shared email utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.email.abstraction import IEmailUtility
    >>> from inspect import signature
    >>> 'to' in signature(IEmailUtility.send).parameters
    True
"""

from abc import abstractmethod

from utilities.abstraction import IUtility


class IEmailUtility(IUtility):
    """Define the shared email utility contract.

    Attributes:
        None.

    Methods:
        send(to, subject, text, *, html=None) (None): Send I email utility.

    Example:
        >>> from utilities.email.abstraction import IEmailUtility
        >>> from inspect import signature
        >>> 'to' in signature(IEmailUtility.send).parameters
        True
    """

    @abstractmethod
    async def send(self, to: str, subject: str, text: str, *, html: str | None = None) -> None:
        """Send I email utility.

        Args:
            to (str): To.
            subject (str): Subject.
            text (str): Text.
            html (str | None): Html.

        Returns:
            None.

        Raises:
            None.
        """
