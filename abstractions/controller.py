import inspect
from abc import ABC, abstractmethod
from typing import Any

from fastapi import APIRouter

from abstractions.abstraction import ILayer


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
        async def endpoint(**kwargs: Any) -> Any:
            return await cls().handle(**kwargs)

        signature = inspect.signature(cls.handle, eval_str=True)
        endpoint.__signature__ = signature.replace(parameters=list(signature.parameters.values())[1:])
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
