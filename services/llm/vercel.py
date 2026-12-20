from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.openai_compatible import VercelGatewayLLMUtility


# The AI Gateway of Vercel: one key for the models of many providers.
class VercelClientService(ILLMClientService):
    def __init__(
        self,
        llm_utility: VercelGatewayLLMUtility = Depends(
            UtilityDependency(
                key=Utility.VERCEL_GATEWAY_LLM,
            )
        ),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        return LLMProvider.VERCEL

    @property
    def entity(self) -> str:
        return Service.VERCEL_CLIENT_SERVICE
