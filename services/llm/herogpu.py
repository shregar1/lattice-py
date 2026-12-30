"""Implement hero GPU client business operations.

Import HeroGPUClientService from services.llm.herogpu. Resolve the service through its dependency provider before invoking business operations.

Class:
    HeroGPUClientService: Implement hero GPU client business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.herogpu import HeroGPUClientService
    >>> from inspect import signature
    >>> 'llm_utility' in signature(HeroGPUClientService).parameters
    True
"""

from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.herogpu import HeroGPULLMUtility

_LLM_DEPENDENCY = Depends(UtilityDependency(key=Utility.HEROGPU_LLM))


# Small models that each do one task, such as "zlm-v1-iab-classify-edge". Pass json_output for data.
class HeroGPUClientService(ILLMClientService):
    """Implement hero GPU client business operations.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from services.llm.herogpu import HeroGPUClientService
        >>> from inspect import signature
        >>> 'llm_utility' in signature(HeroGPUClientService).parameters
        True
    """

    def __init__(
        self,
        llm_utility: HeroGPULLMUtility = _LLM_DEPENDENCY,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize HeroGPUClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (HeroGPULLMUtility): Injected hero GPULLM utility.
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
        """Return provider for HeroGPUClientService.

        Args:
            None.

        Returns:
            str: LLM provider HEROGPU returned to the caller.

        Raises:
            None.
        """
        return LLMProvider.HEROGPU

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
        return Service.HEROGPU_CLIENT_SERVICE
