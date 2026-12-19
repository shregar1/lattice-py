from typing import Any

from factories.abstraction import IFactory
from utilities.messaging import (
    IMessagingUtility,
    SlackMessagingUtility,
    TeamsMessagingUtility,
    TelegramMessagingUtility,
    WhatsAppMessagingUtility,
)


class MessagingFactory(IFactory[IMessagingUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "slack": SlackMessagingUtility,
            "teams": TeamsMessagingUtility,
            "telegram": TelegramMessagingUtility,
            "whatsapp": WhatsAppMessagingUtility,
        }
