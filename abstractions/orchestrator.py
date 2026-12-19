from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class OrchestratorLayer(ILayer, ABC):
    @abstractmethod
    async def execute(self, request: DTOLayer) -> DTOLayer:
        pass

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
