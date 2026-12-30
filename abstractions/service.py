from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class ServiceLayer(ILayer):
    """Common context shared by all services."""


class RequestServiceLayer(ServiceLayer, ABC):
    @abstractmethod
    async def run(self, request: DTOLayer) -> DTOLayer:
        pass
