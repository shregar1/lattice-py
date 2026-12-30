"""Provide reusable send grid email operations.

Import SendGridEmailUtility from utilities.email.sendgrid.

Class:
    SendGridEmailUtility: Provide reusable send grid email operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.email.sendgrid import SendGridEmailUtility
    >>> hasattr(SendGridEmailUtility, "API_URL")
    True
"""

from typing import Any

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.email.abstraction import IEmailUtility
from utilities.env import first_env
from utilities.webhook import WebhookUtility


class SendGridEmailUtility(IEmailUtility):
    """Provide reusable send grid email operations.

    Attributes:
        API_URL (str): Named value for api url.
        api_key (bool): Api key.
        sender (bool): Sender.
        sender_name (bool): Sender name.
        webhook_utility (bool): Webhook utility.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(to, subject, text, *, html=None) (None): Send send grid email utility.

    Example:
        >>> from utilities.email.sendgrid import SendGridEmailUtility
        >>> hasattr(SendGridEmailUtility, "API_URL")
        True
    """

    API_URL: str = "https://api.sendgrid.com/v3/mail/send"

    def __init__(
        self,
        api_key: str | None = None,
        sender: str | None = None,
        sender_name: str | None = None,
        webhook_utility: WebhookUtility | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize SendGridEmailUtility.

        Args:
            api_key (str | None): Api key.
            sender (str | None): Sender.
            sender_name (str | None): Sender name.
            webhook_utility (WebhookUtility | None): Webhook utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.api_key = api_key or first_env("SENDGRID_API_KEY")
        self.sender = sender or first_env("EMAIL_FROM")
        self.sender_name = sender_name or first_env("EMAIL_FROM_NAME")
        self.webhook_utility = webhook_utility or UtilityDependency(Utility.WEBHOOK).resolve()

    async def send(self, to: str, subject: str, text: str, *, html: str | None = None) -> None:
        """Send send grid email utility.

        Args:
            to (str): To.
            subject (str): Subject.
            text (str): Text.
            html (str | None): Html.

        Returns:
            None.

        Raises:
            RuntimeError: Set SENDGRID_API_KEY and EMAIL_FROM. SendGrid rejected the email (status result['status code']).
        """
        if not self.api_key or not self.sender:
            raise RuntimeError("Set SENDGRID_API_KEY and EMAIL_FROM")
        sender: dict[str, str] = {"email": self.sender}
        if self.sender_name:
            sender["name"] = self.sender_name
        content = [{"type": "text/plain", "value": text}]
        if html is not None:
            content.append({"type": "text/html", "value": html})
        result = await self.webhook_utility.post(
            self.API_URL,
            {
                "personalizations": [{"to": [{"email": to}], "subject": subject}],
                "from": sender,
                "content": content,
            },
            headers={"authorization": f"Bearer {self.api_key}"},
        )
        if not result["ok"]:
            raise RuntimeError(f"SendGrid rejected the email (status {result['status_code']})")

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
