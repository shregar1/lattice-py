from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class TeamsMessagingUtility(IMessagingUtility):
    def __init__(
        self,
        webhook_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.webhook_url = webhook_url or first_env("TEAMS_WEBHOOK_URL")

    async def send(
        self, text: str, *, title: str = "Notification", theme_color: str = "0076D7", **options: Any
    ) -> dict[str, Any]:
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
        return type(self).__name__
