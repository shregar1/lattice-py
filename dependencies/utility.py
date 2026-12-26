from typing import Any

from dependencies.abstraction import IDependency


class UtilityDependency(IDependency):
    def factory(self) -> Any:
        from factories.utility import UtilityFactory

        return UtilityFactory()
