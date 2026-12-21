from typing import Any

from utilities.abstraction import IUtility
from utilities.env import first_env
from utilities.webhook import WebhookUtility


class SMSUtility(IUtility):
    def __init__(
        self,
        api_url: str | None = None,
        api_key: str | None = None,
        sender: str | None = None,
        webhook_utility: WebhookUtility | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.api_url = api_url or first_env("SMS_API_URL")
        self.api_key = api_key or first_env("SMS_API_KEY")
        self.sender = sender or first_env("SMS_FROM")
        self.webhook_utility = webhook_utility or WebhookUtility()

    async def send(self, to: str, message: str) -> None:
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
        return type(self).__name__
