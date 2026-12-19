from abc import abstractmethod

from utilities.abstraction import IUtility


class IEmailUtility(IUtility):
    @abstractmethod
    async def send(self, to: str, subject: str, text: str, *, html: str | None = None) -> None:
        pass
