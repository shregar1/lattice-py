"""Define API decorator behavior for IDecorator.

Import APIDecorator, api from decorators.api.

Class:
    APIDecorator: Define API decorator behavior for IDecorator.

Method:
    None.

Var:
    api (Any): Api.

Example:
    >>> from decorators.api import APIDecorator
    >>> from inspect import signature
    >>> 'definition' in signature(APIDecorator.decorate).parameters
    True
"""

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from fastapi import params

from abstractions.router import API_ATTRIBUTE
from decorators.abstraction import IDecorator

if TYPE_CHECKING:
    from dtos.middleware import APIDTO


class APIDecorator(IDecorator):
    """Define API decorator behavior for IDecorator.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        decorate(definition, *, dependencies=...) (Callable): Attach the API definition and dependencies to the decorated handler.

    Example:
        >>> from decorators.api import APIDecorator
        >>> from inspect import signature
        >>> 'definition' in signature(APIDecorator.decorate).parameters
        True
    """

    def decorate(self, definition: "APIDTO", *, dependencies: Sequence[params.Depends] = ()) -> Callable:
        """Attach the API definition and dependencies to the decorated handler.

        Args:
            definition ('APIDTO'): Definition.
            dependencies (Sequence[params.Depends]): Inputs required before this operation can run.

        Returns:
            Callable: Decorator returned to the caller.

        Raises:
            None.
        """

        def decorator(handle: Callable) -> Callable:
            """Attach the API definition and dependencies to the decorated handler.

            Args:
                handle (Callable): Handle.

            Returns:
                Callable: Handle returned to the caller.

            Raises:
                ValueError: Duplicate API declaration.
            """
            if hasattr(handle, API_ATTRIBUTE):
                raise ValueError("Duplicate API declaration")
            setattr(handle, API_ATTRIBUTE, (definition, tuple(dependencies)))
            return handle

        return decorator

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "APIDecorator"


api = APIDecorator().decorate
