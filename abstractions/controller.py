"""Provide common behavior for the controller layer.

Import ControllerLayer from abstractions.controller.

Class:
    ControllerLayer: Provide common behavior for the controller layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.controller import ControllerLayer
    >>> from inspect import signature
    >>> 'args' in signature(ControllerLayer.handle).parameters
    True
"""

import inspect
from abc import ABC, abstractmethod
from typing import Any

from fastapi import APIRouter, Depends

from abstractions.abstraction import ILayer
from abstractions.dependency import constructor_signature
from abstractions.router import API_ATTRIBUTE, add_api, with_status
from exceptions.app import ApplicationError
from factories.exception import ExceptionFactory


class ControllerLayer(ILayer, ABC):
    """Provide common behavior for the controller layer.

    Attributes:
        path (str): Location of the target resource.
        methods (tuple[str, ...]): Methods.
        tags (tuple[str, ...]): Tags.
        status_code (int): HTTP status sent to the caller.

    Methods:
        handle(*args, **kwargs) (Any): Handle the controller layer request and return its response.
        register(router) (None): Expose the controller handler as a route with its constructor dependencies.

    Example:
        >>> from abstractions.controller import ControllerLayer
        >>> from inspect import signature
        >>> 'args' in signature(ControllerLayer.handle).parameters
        True
    """

    path: str = ""
    methods: tuple[str, ...] = ("GET",)
    tags: tuple[str, ...] = ()
    status_code: int = 200

    @abstractmethod
    async def handle(self, *args: Any, **kwargs: Any) -> Any:
        """Handle the controller layer request and return its response.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            Any: Response for the controller layer endpoint.

        Raises:
            None.
        """

    @classmethod
    def register(cls, router: APIRouter) -> None:
        # Each request gets its own controller, so request context is never shared.
        """Expose the controller handler as a route with its constructor dependencies.

        Args:
            router (APIRouter): Router that receives endpoint registrations.

        Returns:
            None.

        Raises:
            None.
        """
        definition, dependencies = getattr(cls.handle, API_ATTRIBUTE, (None, ()))

        async def construct(**values: Any) -> Any:
            """Instantiate the controller from resolved constructor arguments.

            Args:
                values (Any): Values.

            Returns:
                Any: Construct result.

            Raises:
                None.
            """
            return cls(**values)

        construct.__signature__ = constructor_signature(cls)

        async def endpoint(*, _controller: Any, **kwargs: Any) -> Any:
            """Invoke the resolved controller and adapt its result for FastAPI.

            Args:
                _controller (Any): Controller.
                kwargs (Any): Additional keyword arguments.

            Returns:
                Any: Endpoint result.

            Raises:
                None.
            """
            try:
                response = await _controller.handle(**kwargs)
            except ApplicationError as error:
                raise ExceptionFactory().translate(error) from error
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
