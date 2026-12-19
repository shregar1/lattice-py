from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class SlackMessagingUtility(IMessagingUtility):
    def __init__(
        self,
        webhook_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.webhook_url = webhook_url or first_env("SLACK_WEBHOOK_URL")

    async def send(self, text: str, *, channel: str | None = None, **options: Any) -> dict[str, Any]:
        if not self.webhook_url:
            raise RuntimeError("Set SLACK_WEBHOOK_URL")
        payload = {"text": text, **options}
        if channel:
            payload["channel"] = channel
        return await self.webhook_utility.post(self.webhook_url, payload)

    @property
    def entity(self) -> str:
        return type(self).__name__
