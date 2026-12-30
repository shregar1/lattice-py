import inspect
from abc import ABC, abstractmethod
from typing import Any

from fastapi import APIRouter, Depends

from abstractions.abstraction import ILayer
from abstractions.dependency import constructor_signature
from abstractions.router import API_ATTRIBUTE, add_api, with_status


class ControllerLayer(ILayer, ABC):
    path: str = ""
    methods: tuple[str, ...] = ("GET",)
    tags: tuple[str, ...] = ()
    status_code: int = 200

    @abstractmethod
    async def handle(self, *args: Any, **kwargs: Any) -> Any:
        pass

    @classmethod
    def register(cls, router: APIRouter) -> None:
        # Each request gets its own controller, so request context is never shared.
        definition, dependencies = getattr(cls.handle, API_ATTRIBUTE, (None, ()))

        async def construct(**values: Any) -> Any:
            return cls(**values)

        construct.__signature__ = constructor_signature(cls)

        async def endpoint(*, _controller: Any, **kwargs: Any) -> Any:
            response = await _controller.handle(**kwargs)
            return with_status(response, definition.status_code) if definition else response

        signature = inspect.signature(cls.handle, eval_str=True)
        params = list(signature.parameters.values())[1:]
        params.append(
            inspect.Parameter("_controller", inspect.Parameter.KEYWORD_ONLY, default=Depends(construct))
        )
        endpoint.__signature__ = signature.replace(parameters=params)
        if definition is not None:
            add_api(router, endpoint, cls.__name__, definition, dependencies)
            return
        router.add_api_route(
            cls.path,
            endpoint,
            methods=list(cls.methods),
            tags=list(cls.tags),
            status_code=cls.status_code,
            name=cls.__name__,
        )
