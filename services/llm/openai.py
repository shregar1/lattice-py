from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.openai import OpenAILLMUtility


class OpenAIClientService(ILLMClientService):
    def __init__(
        self,
        llm_utility: OpenAILLMUtility = Depends(
            UtilityDependency(
                key=Utility.OPENAI_LLM,
            )
        ),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        return LLMProvider.OPENAI

    @property
    def entity(self) -> str:
        return Service.OPENAI_CLIENT_SERVICE
