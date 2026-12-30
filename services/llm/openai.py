"""Implement open AI client business operations.

Import OpenAIClientService from services.llm.openai. Resolve the service through its dependency provider before invoking business operations.

Class:
    OpenAIClientService: Implement open AI client business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.openai import OpenAIClientService
    >>> from inspect import signature
    >>> 'llm_utility' in signature(OpenAIClientService).parameters
    True
"""

from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.openai import OpenAILLMUtility

_LLM_DEPENDENCY = Depends(UtilityDependency(key=Utility.OPENAI_LLM))


class OpenAIClientService(ILLMClientService):
    """Implement open AI client business operations.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from services.llm.openai import OpenAIClientService
        >>> from inspect import signature
        >>> 'llm_utility' in signature(OpenAIClientService).parameters
        True
    """

    def __init__(
        self,
        llm_utility: OpenAILLMUtility = _LLM_DEPENDENCY,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize OpenAIClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (OpenAILLMUtility): Injected open AILLM utility.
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
        """Return provider for OpenAIClientService.

        Args:
            None.

        Returns:
            str: LLM provider OPENAI returned to the caller.

        Raises:
            None.
        """
        return LLMProvider.OPENAI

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
        return Service.OPENAI_CLIENT_SERVICE
