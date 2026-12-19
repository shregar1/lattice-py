from abc import abstractmethod
from typing import Any

from utilities.abstraction import IUtility
from utilities.webhook import WebhookUtility


class IMessagingUtility(IUtility):
    def __init__(self, webhook_utility: WebhookUtility | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.webhook_utility = webhook_utility or WebhookUtility()

    @abstractmethod
    async def send(self, text: str, **options: Any) -> dict[str, Any]:
        pass
