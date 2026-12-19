from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class TelegramMessagingUtility(IMessagingUtility):
    def __init__(
        self,
        bot_token: str | None = None,
        chat_id: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.bot_token = bot_token or first_env("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or first_env("TELEGRAM_CHAT_ID")

    async def send(self, text: str, *, chat_id: str | None = None, **options: Any) -> dict[str, Any]:
        target = chat_id or self.chat_id
        if not self.bot_token or not target:
            raise RuntimeError("Set TELEGRAM_BOT_TOKEN and a chat id")
        return await self.webhook_utility.post(
            f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            {"chat_id": target, "text": text, **options},
        )

    @property
    def entity(self) -> str:
        return type(self).__name__
