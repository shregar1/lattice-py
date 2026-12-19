from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer


class DecoratorLayer(ILayer, ABC):
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
