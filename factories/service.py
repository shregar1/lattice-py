from typing import Any

from factories.abstraction import IFactory
from services import IService


class ServiceFactory(IFactory[IService]):
    # Add each service here under the name used to ask for it.
    def registry(self) -> dict[str, type[Any]]:
        return {}
