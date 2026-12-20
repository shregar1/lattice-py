from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.claude import ClaudeLLMUtility


class AnthropicClientService(ILLMClientService):
    def __init__(
        self,
        llm_utility: ClaudeLLMUtility = Depends(
            UtilityDependency(
                key=Utility.CLAUDE_LLM,
            )
        ),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        return LLMProvider.ANTHROPIC

    @property
    def entity(self) -> str:
        return Service.ANTHROPIC_CLIENT_SERVICE
