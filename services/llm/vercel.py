"""Implement vercel client business operations.

Import VercelClientService from services.llm.vercel. Resolve the service through its dependency provider before invoking business operations.

Class:
    VercelClientService: Implement vercel client business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.vercel import VercelClientService
    >>> from inspect import signature
    >>> 'llm_utility' in signature(VercelClientService).parameters
    True
"""

from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.vercel import VercelGatewayLLMUtility

_LLM_DEPENDENCY = Depends(UtilityDependency(key=Utility.VERCEL_GATEWAY_LLM))


# The AI Gateway of Vercel: one key for the models of many providers.
class VercelClientService(ILLMClientService):
    """Implement vercel client business operations.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from services.llm.vercel import VercelClientService
        >>> from inspect import signature
        >>> 'llm_utility' in signature(VercelClientService).parameters
        True
    """

    def __init__(
        self,
        llm_utility: VercelGatewayLLMUtility = _LLM_DEPENDENCY,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize VercelClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (VercelGatewayLLMUtility): Injected vercel gateway LLM utility.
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
        """Return provider for VercelClientService.

        Args:
            None.

        Returns:
            str: LLM provider VERCEL returned to the caller.

        Raises:
            None.
        """
        return LLMProvider.VERCEL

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
        return Service.VERCEL_CLIENT_SERVICE
