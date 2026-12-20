from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.openai_compatible import OpenRouterLLMUtility


# One key for the models of many providers: "anthropic/claude-opus-5.5".
class OpenRouterClientService(ILLMClientService):
    def __init__(
        self,
        llm_utility: OpenRouterLLMUtility = Depends(
            UtilityDependency(
                key=Utility.OPENROUTER_LLM,
            )
        ),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        return LLMProvider.OPENROUTER

    @property
    def entity(self) -> str:
        return Service.OPENROUTER_CLIENT_SERVICE
