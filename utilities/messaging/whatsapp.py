"""Provide reusable whats app messaging operations.

Import WhatsAppMessagingUtility from utilities.messaging.whatsapp.

Class:
    WhatsAppMessagingUtility: Provide reusable whats app messaging operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.whatsapp import WhatsAppMessagingUtility
    >>> from inspect import signature
    >>> 'text' in signature(WhatsAppMessagingUtility.send).parameters
    True
"""

from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class WhatsAppMessagingUtility(IMessagingUtility):
    """Provide reusable whats app messaging operations.

    Attributes:
        phone_number_id (bool): Identifier for the phone number.
        access_token (bool): Bearer credential issued to the authenticated user.
        api_url (bool): Api url.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(text, *, to, **options) (dict[str, Any]): Send whats app messaging utility.

    Example:
        >>> from utilities.messaging.whatsapp import WhatsAppMessagingUtility
        >>> from inspect import signature
        >>> 'text' in signature(WhatsAppMessagingUtility.send).parameters
        True
    """

    def __init__(
        self,
        phone_number_id: str | None = None,
        access_token: str | None = None,
        api_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize WhatsAppMessagingUtility.

        Args:
            phone_number_id (str | None): Identifier for the phone number.
            access_token (str | None): Bearer credential issued to the authenticated user.
            api_url (str | None): Api url.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.phone_number_id = phone_number_id or first_env("WHATSAPP_PHONE_NUMBER_ID")
        self.access_token = access_token or first_env("WHATSAPP_ACCESS_TOKEN")
        self.api_url = api_url or first_env("WHATSAPP_API_URL")

    async def send(self, text: str, *, to: str, **options: Any) -> dict[str, Any]:
        """Send whats app messaging utility.

        Args:
            text (str): Text.
            to (str): To.
            options (Any): Options controlling the operation.

        Returns:
            dict[str, Any]: Send result for WhatsAppMessagingUtility.

        Raises:
            RuntimeError: Set WHATSAPP_API_URL, WHATSAPP_PHONE_NUMBER_ID and WHATSAPP_ACCESS_TOKEN.
        """
        if not self.phone_number_id or not self.access_token or not self.api_url:
            raise RuntimeError("Set WHATSAPP_API_URL, WHATSAPP_PHONE_NUMBER_ID and WHATSAPP_ACCESS_TOKEN")
        return await self.webhook_utility.post(
            f"{self.api_url.rstrip('/')}/{self.phone_number_id}/messages",
            {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": to,
                "type": "text",
                "text": {"body": text},
            },
            headers={"authorization": f"Bearer {self.access_token}"},
        )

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
