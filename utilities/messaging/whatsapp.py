from typing import Any

from utilities.env import first_env
from utilities.messaging.abstraction import IMessagingUtility


class WhatsAppMessagingUtility(IMessagingUtility):
    def __init__(
        self,
        phone_number_id: str | None = None,
        access_token: str | None = None,
        api_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.phone_number_id = phone_number_id or first_env("WHATSAPP_PHONE_NUMBER_ID")
        self.access_token = access_token or first_env("WHATSAPP_ACCESS_TOKEN")
        self.api_url = api_url or first_env("WHATSAPP_API_URL")

    async def send(self, text: str, *, to: str, **options: Any) -> dict[str, Any]:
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
        return type(self).__name__
