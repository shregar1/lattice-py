from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from fastapi import params

from abstractions.router import API_ATTRIBUTE
from decorators.abstraction import IDecorator

if TYPE_CHECKING:
    from dtos.middleware import APIDTO


class APIDecorator(IDecorator):
    def decorate(self, definition: "APIDTO", *, dependencies: Sequence[params.Depends] = ()) -> Callable:
        def decorator(handle: Callable) -> Callable:
            if hasattr(handle, API_ATTRIBUTE):
                raise ValueError("Duplicate API declaration")
            setattr(handle, API_ATTRIBUTE, (definition, tuple(dependencies)))
            return handle

        return decorator

    @property
    def entity(self) -> str:
        return "APIDecorator"


api = APIDecorator().decorate
