from typing import Any

from dependencies.abstraction import IDependency


class ServiceDependency(IDependency):
    def factory(self) -> Any:
        from factories.service import ServiceFactory

        return ServiceFactory()
