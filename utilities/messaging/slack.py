"""Provide reusable slack messaging operations.

Import SlackMessagingUtility from utilities.messaging.slack.

Class:
    SlackMessagingUtility: Provide reusable slack messaging operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.slack import SlackMessagingUtility
    >>> from inspect import signature
    >>> 'text' in signature(SlackMessagingUtility.send).parameters
    True
"""

from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class SlackMessagingUtility(IMessagingUtility):
    """Provide reusable slack messaging operations.

    Attributes:
        webhook_url (bool): Webhook url.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(text, *, channel=None, **options) (dict[str, Any]): Send slack messaging utility.

    Example:
        >>> from utilities.messaging.slack import SlackMessagingUtility
        >>> from inspect import signature
        >>> 'text' in signature(SlackMessagingUtility.send).parameters
        True
    """

    def __init__(
        self,
        webhook_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize SlackMessagingUtility with webhook_url, args, kwargs.

        Args:
            webhook_url (str | None): Webhook url.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.webhook_url = webhook_url or first_env("SLACK_WEBHOOK_URL")

    async def send(self, text: str, *, channel: str | None = None, **options: Any) -> dict[str, Any]:
        """Send slack messaging utility.

        Args:
            text (str): Text.
            channel (str | None): Channel.
            options (Any): Options controlling the operation.

        Returns:
            dict[str, Any]: Send result for SlackMessagingUtility.

        Raises:
            RuntimeError: Set SLACK_WEBHOOK_URL.
        """
        if not self.webhook_url:
            raise RuntimeError("Set SLACK_WEBHOOK_URL")
        payload = {"text": text, **options}
        if channel:
            payload["channel"] = channel
        return await self.webhook_utility.post(self.webhook_url, payload)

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
