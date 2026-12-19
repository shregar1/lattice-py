from typing import Any

from utilities.email.abstraction import IEmailUtility
from utilities.env import first_env
from utilities.webhook import WebhookUtility


class SendGridEmailUtility(IEmailUtility):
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
        super().__init__(*args, **kwargs)
        self.api_key = api_key or first_env("SENDGRID_API_KEY")
        self.sender = sender or first_env("EMAIL_FROM")
        self.sender_name = sender_name or first_env("EMAIL_FROM_NAME")
        self.webhook_utility = webhook_utility or WebhookUtility()

    async def send(self, to: str, subject: str, text: str, *, html: str | None = None) -> None:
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
        return type(self).__name__
