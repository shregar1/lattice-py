import smtplib
import ssl
from email.message import EmailMessage
from typing import Any

from utilities.blocking_io import run_blocking
from utilities.email.abstraction import IEmailUtility
from utilities.env import first_env


class SMTPEmailUtility(IEmailUtility):
    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        username: str | None = None,
        password: str | None = None,
        sender: str | None = None,
        use_tls: bool = True,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.host = host or first_env("SMTP_HOST")
        self.port = int(port or first_env("SMTP_PORT", default="587"))
        self.username = username or first_env("SMTP_USERNAME")
        self.password = password or first_env("SMTP_PASSWORD")
        self.sender = sender or first_env("EMAIL_FROM")
        self.use_tls = use_tls

    async def send(self, to: str, subject: str, text: str, *, html: str | None = None) -> None:
        if not self.host or not self.sender:
            raise RuntimeError("Set SMTP_HOST and EMAIL_FROM")
        message = EmailMessage()
        message["From"] = self.sender
        message["To"] = to
        message["Subject"] = subject
        message.set_content(text)
        if html is not None:
            message.add_alternative(html, subtype="html")
        await run_blocking(self._deliver, message)

    def _deliver(self, message: EmailMessage) -> None:
        with smtplib.SMTP(self.host, self.port, timeout=30) as client:
            if self.use_tls:
                client.starttls(context=ssl.create_default_context())
            if self.username and self.password:
                client.login(self.username, self.password)
            client.send_message(message)

    @property
    def entity(self) -> str:
        return type(self).__name__
