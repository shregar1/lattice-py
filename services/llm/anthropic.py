"""Implement anthropic client business operations.

Import AnthropicClientService from services.llm.anthropic. Resolve the service through its dependency provider before invoking business operations.

Class:
    AnthropicClientService: Implement anthropic client business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.anthropic import AnthropicClientService
    >>> from inspect import signature
    >>> 'llm_utility' in signature(AnthropicClientService).parameters
    True
"""

from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.claude import ClaudeLLMUtility

_LLM_DEPENDENCY = Depends(UtilityDependency(key=Utility.CLAUDE_LLM))


class AnthropicClientService(ILLMClientService):
    """Implement anthropic client business operations.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from services.llm.anthropic import AnthropicClientService
        >>> from inspect import signature
        >>> 'llm_utility' in signature(AnthropicClientService).parameters
        True
    """

    def __init__(
        self,
        llm_utility: ClaudeLLMUtility = _LLM_DEPENDENCY,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize AnthropicClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (ClaudeLLMUtility): Injected claude LLM utility.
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
        """Return provider for AnthropicClientService.

        Args:
            None.

        Returns:
            str: LLM provider ANTHROPIC returned to the caller.

        Raises:
            None.
        """
        return LLMProvider.ANTHROPIC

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
        return Service.ANTHROPIC_CLIENT_SERVICE
