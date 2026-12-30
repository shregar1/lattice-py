"""Provide reusable SMS operations.

Import SMSUtility from utilities.messaging.sms.

Class:
    SMSUtility: Provide reusable SMS operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.sms import SMSUtility
    >>> from inspect import signature
    >>> 'to' in signature(SMSUtility.send).parameters
    True
"""

from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility
from utilities.webhook import WebhookUtility


class SMSUtility(IMessagingUtility):
    """Provide reusable SMS operations.

    Attributes:
        api_url (bool): Api url.
        api_key (bool): Api key.
        sender (bool): Sender.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(to, message) (None): Send SMS utility.

    Example:
        >>> from utilities.messaging.sms import SMSUtility
        >>> from inspect import signature
        >>> 'to' in signature(SMSUtility.send).parameters
        True
    """

    def __init__(
        self,
        api_url: str | None = None,
        api_key: str | None = None,
        sender: str | None = None,
        webhook_utility: WebhookUtility | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize SMSUtility.

        Args:
            api_url (str | None): Api url.
            api_key (str | None): Api key.
            sender (str | None): Sender.
            webhook_utility (WebhookUtility | None): Webhook utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(webhook_utility, *args, **kwargs)
        self.api_url = api_url or first_env("SMS_API_URL")
        self.api_key = api_key or first_env("SMS_API_KEY")
        self.sender = sender or first_env("SMS_FROM")

    async def send(self, to: str, message: str) -> None:
        """Send SMS utility.

        Args:
            to (str): To.
            message (str): Message associated with the operation.

        Returns:
            None.

        Raises:
            RuntimeError: Set SMS_API_URL. SMS provider rejected the message (status result['status code']).
        """
        if not self.api_url:
            raise RuntimeError("Set SMS_API_URL")
        result = await self.webhook_utility.post(
            self.api_url,
            {"to": to, "message": message, "from": self.sender},
            headers={"authorization": f"Bearer {self.api_key}"} if self.api_key else None,
        )
        if not result["ok"]:
            raise RuntimeError(f"SMS provider rejected the message (status {result['status_code']})")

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
