"""Provide reusable telegram messaging operations.

Import TelegramMessagingUtility from utilities.messaging.telegram.

Class:
    TelegramMessagingUtility: Provide reusable telegram messaging operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.messaging.telegram import TelegramMessagingUtility
    >>> from inspect import signature
    >>> 'text' in signature(TelegramMessagingUtility.send).parameters
    True
"""

from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class TelegramMessagingUtility(IMessagingUtility):
    """Provide reusable telegram messaging operations.

    Attributes:
        bot_token (bool): Bot token.
        chat_id (bool): Identifier for the chat.
        entity (str): Name used to identify the component within its layer.

    Methods:
        send(text, *, chat_id=None, **options) (dict[str, Any]): Send telegram messaging utility.

    Example:
        >>> from utilities.messaging.telegram import TelegramMessagingUtility
        >>> from inspect import signature
        >>> 'text' in signature(TelegramMessagingUtility.send).parameters
        True
    """

    def __init__(
        self,
        bot_token: str | None = None,
        chat_id: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize TelegramMessagingUtility.

        Args:
            bot_token (str | None): Bot token.
            chat_id (str | None): Identifier for the chat.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.bot_token = bot_token or first_env("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or first_env("TELEGRAM_CHAT_ID")

    async def send(self, text: str, *, chat_id: str | None = None, **options: Any) -> dict[str, Any]:
        """Send telegram messaging utility.

        Args:
            text (str): Text.
            chat_id (str | None): Identifier for the chat.
            options (Any): Options controlling the operation.

        Returns:
            dict[str, Any]: Send result for TelegramMessagingUtility.

        Raises:
            RuntimeError: Set TELEGRAM_BOT_TOKEN and a chat id.
        """
        target = chat_id or self.chat_id
        if not self.bot_token or not target:
            raise RuntimeError("Set TELEGRAM_BOT_TOKEN and a chat id")
        return await self.webhook_utility.post(
            f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            {"chat_id": target, "text": text, **options},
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
