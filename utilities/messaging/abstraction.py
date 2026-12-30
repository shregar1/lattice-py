"""Define the common interface for utilities.messaging.

Extend IMessagingUtility when adding implementations to utilities.messaging.

Class:
    IMessagingUtility: Define the shared messaging utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.abstraction import IMessagingUtility
    >>> from inspect import signature
    >>> 'text' in signature(IMessagingUtility.send).parameters
    True
"""

from abc import abstractmethod
from typing import Any

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.abstraction import IUtility
from utilities.webhook import WebhookUtility


class IMessagingUtility(IUtility):
    """Define the shared messaging utility contract.

    Attributes:
        webhook_utility (bool): Webhook utility.

    Methods:
        send(text, **options) (dict[str, Any]): Send I messaging utility.

    Example:
        >>> from utilities.messaging.abstraction import IMessagingUtility
        >>> from inspect import signature
        >>> 'text' in signature(IMessagingUtility.send).parameters
        True
    """

    def __init__(self, webhook_utility: WebhookUtility | None = None, *args: Any, **kwargs: Any) -> None:
        """Initialize IMessagingUtility with webhook_utility, args, kwargs.

        Args:
            webhook_utility (WebhookUtility | None): Webhook utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.webhook_utility = webhook_utility or UtilityDependency(Utility.WEBHOOK).resolve()

    @abstractmethod
    async def send(self, text: str, **options: Any) -> dict[str, Any]:
        """Send I messaging utility.

        Args:
            text (str): Text.
            options (Any): Options controlling the operation.

        Returns:
            dict[str, Any]: Send result for IMessagingUtility.

        Raises:
            None.
        """
