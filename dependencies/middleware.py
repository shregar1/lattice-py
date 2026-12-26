from typing import Any

from dependencies.abstraction import IDependency


class MiddlewareDependency(IDependency):
    def factory(self) -> Any:
        from factories.middleware import MiddlewareFactory

        return MiddlewareFactory()
