from typing import Any

from dependencies.abstraction import IDependency


class RepositoryDependency(IDependency):
    def factory(self) -> Any:
        from factories.repository import RepositoryFactory

        return RepositoryFactory()
