import inspect
from typing import Any

from dependencies.abstraction import IDependency


class ModelDependency(IDependency):
    def factory(self) -> Any:
        from factories.model import ModelFactory

        return ModelFactory()

    @property
    def __signature__(self) -> inspect.Signature:
        return inspect.Signature()

    def resolve(self, *args: Any, **kwargs: Any) -> type:
        return self.factory().get_class(self.key)
