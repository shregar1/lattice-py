from typing import Any

from fastapi import Depends

from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from dependencies.utility import UtilityDependency
from services.llm.abstraction import ILLMClientService
from utilities.llm.herogpu import HeroGPULLMUtility


# Small models that each do one task, such as "zlm-v1-iab-classify-edge". Pass json_output for data.
class HeroGPUClientService(ILLMClientService):
    def __init__(
        self,
        llm_utility: HeroGPULLMUtility = Depends(
            UtilityDependency(
                key=Utility.HEROGPU_LLM,
            )
        ),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(llm_utility, *args, **kwargs)

    @property
    def provider(self) -> str:
        return LLMProvider.HEROGPU

    @property
    def entity(self) -> str:
        return Service.HEROGPU_CLIENT_SERVICE
