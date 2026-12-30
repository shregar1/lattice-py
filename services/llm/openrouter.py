"""Implement open router client business operations.

Import OpenRouterClientService from services.llm.openrouter. Resolve the service through its dependency provider before invoking business operations.

Class:
    OpenRouterClientService: Implement open router client business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.openrouter import OpenRouterClientService
    >>> from inspect import signature
    >>> 'llm_utility' in signature(OpenRouterClientService).parameters
    True
"""

from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.openrouter import OpenRouterLLMUtility

_LLM_DEPENDENCY = Depends(UtilityDependency(key=Utility.OPENROUTER_LLM))


# One key for the models of many providers: "anthropic/claude-opus-5.5".
class OpenRouterClientService(ILLMClientService):
    """Implement open router client business operations.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from services.llm.openrouter import OpenRouterClientService
        >>> from inspect import signature
        >>> 'llm_utility' in signature(OpenRouterClientService).parameters
        True
    """

    def __init__(
        self,
        llm_utility: OpenRouterLLMUtility = _LLM_DEPENDENCY,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize OpenRouterClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (OpenRouterLLMUtility): Injected open router LLM utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        """Return provider for OpenRouterClientService.

        Args:
            None.

        Returns:
            str: LLM provider OPENROUTER returned to the caller.

        Raises:
            None.
        """
        return LLMProvider.OPENROUTER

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
        return Service.OPENROUTER_CLIENT_SERVICE
