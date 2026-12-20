from typing import Any

from abstractions.service import ServiceLayer
from factories.abstraction import IFactory


class ServiceFactory(IFactory[ServiceLayer]):
    # Add each service here under its name in constants/layer/service.py.
    def registry(self) -> dict[str, type[Any]]:
        return {}
