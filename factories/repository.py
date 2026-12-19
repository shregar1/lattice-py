from typing import Any

from factories.abstraction import IFactory
from repositories import IRepository


class RepositoryFactory(IFactory[IRepository]):
    # Add each repository here under the name used to ask for it.
    def registry(self) -> dict[str, type[Any]]:
        return {}
