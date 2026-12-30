"""Provide reusable teams messaging operations.

Import TeamsMessagingUtility from utilities.messaging.teams.

Class:
    TeamsMessagingUtility: Provide reusable teams messaging operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.teams import TeamsMessagingUtility
    >>> from inspect import signature
    >>> 'text' in signature(TeamsMessagingUtility.send).parameters
    True
"""

from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class TeamsMessagingUtility(IMessagingUtility):
    """Provide reusable teams messaging operations.

    Attributes:
        webhook_url (bool): Webhook url.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(text, *, title='Notification', theme_color='0076D7', **options) (dict[str, Any]): Send teams messaging utility.

    Example:
        >>> from utilities.messaging.teams import TeamsMessagingUtility
        >>> from inspect import signature
        >>> 'text' in signature(TeamsMessagingUtility.send).parameters
        True
    """

    def __init__(
        self,
        webhook_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize TeamsMessagingUtility with webhook_url, args, kwargs.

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
        self.webhook_url = webhook_url or first_env("TEAMS_WEBHOOK_URL")

    async def send(
        self, text: str, *, title: str = "Notification", theme_color: str = "0076D7", **options: Any
    ) -> dict[str, Any]:
        """Send teams messaging utility.

        Args:
            text (str): Text.
            title (str): Title.
            theme_color (str): Theme color.
            options (Any): Options controlling the operation.

        Returns:
            dict[str, Any]: Send result for TeamsMessagingUtility.

        Raises:
            RuntimeError: Set TEAMS_WEBHOOK_URL.
        """
        if not self.webhook_url:
            raise RuntimeError("Set TEAMS_WEBHOOK_URL")
        return await self.webhook_utility.post(
            self.webhook_url,
            {
                "@type": "MessageCard",
                "@context": "https://schema.org/extensions",
                "summary": title,
                "themeColor": theme_color,
                "title": title,
                "text": text,
            },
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
