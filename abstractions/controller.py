import inspect
from abc import ABC, abstractmethod
from typing import Any

from fastapi import APIRouter

from abstractions.abstraction import ILayer
from abstractions.router import API_ATTRIBUTE, add_api, with_status


class ControllerLayer(ILayer, ABC):
    path: str = ""
    methods: list[str] = ["GET"]
    tags: list[str] = []
    status_code: int = 200

    @abstractmethod
    async def handle(self, *args: Any, **kwargs: Any) -> Any:
        pass

    @classmethod
    def register(cls, router: APIRouter) -> None:
        # Each request gets its own controller, so request context is never shared.
        definition, dependencies = getattr(cls.handle, API_ATTRIBUTE, (None, ()))

        async def endpoint(**kwargs: Any) -> Any:
            response = await cls().handle(**kwargs)
            return with_status(response, definition.status_code) if definition else response

        signature = inspect.signature(cls.handle, eval_str=True)
        endpoint.__signature__ = signature.replace(parameters=list(signature.parameters.values())[1:])
        if definition is not None:
            add_api(router, endpoint, cls.__name__, definition, dependencies)
            return
        router.add_api_route(
            cls.path,
            endpoint,
            methods=cls.methods,
            tags=list(cls.tags),
            status_code=cls.status_code,
            name=cls.__name__,
        )

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
