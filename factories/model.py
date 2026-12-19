from typing import Any

from factories.abstraction import IFactory
from models import IModel


class ModelFactory(IFactory[IModel]):
    # Add each model here under the name used to ask for it.
    def registry(self) -> dict[str, type[Any]]:
        return {}
