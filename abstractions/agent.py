from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class AgentLayer(ILayer, ABC):
    @abstractmethod
    async def run(self, request: DTOLayer) -> DTOLayer:
        pass

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
