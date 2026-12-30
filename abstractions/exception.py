from abc import abstractmethod

from abstractions.abstraction import ILayer


class ExceptionLayer(Exception, ILayer):
    def __init__(self, message: str, key: str, code: str, status_code: int) -> None:
        super().__init__(message)
        self.message = message
        self.key = key
        self.code = code
        self.status_code = status_code

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
