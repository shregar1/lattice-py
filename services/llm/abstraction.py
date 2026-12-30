from abc import abstractmethod
from copy import copy
from typing import Any

from dtos.service.llm import GenerateTextServiceInputDTO, GenerateTextServiceOutputDTO
from services.abstraction import IRequestService
from utilities.llm.abstraction import ILLMUtility


# A client for one provider. The utility knows how to call it; a child says which utility.
class ILLMClientService(IRequestService):
    def __init__(self, llm_utility: ILLMUtility, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.llm_utility = llm_utility

    # The name in LLMProvider.
    @property
    @abstractmethod
    def provider(self) -> str:
        pass

    async def run(self, request: GenerateTextServiceInputDTO) -> GenerateTextServiceOutputDTO:
        self.logger.info(f"Asking {self.provider}")
        utility = self._utility(request.model)
        wants_json = request.json_output or request.response_schema is not None
        response = await utility.generate(
            request.prompt,
            system=request.system,
            json_output=wants_json,
            schema=request.response_schema,
            max_tokens=request.max_tokens,
        )
        return GenerateTextServiceOutputDTO(
            text=response.text,
            data=utility.json_data(response, request.response_schema) if wants_json else None,
            provider=self.provider,
            model=response.model,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
        )

    # The utility can be shared within a request, so another model gets its own copy.
    def _utility(self, model: str | None) -> ILLMUtility:
        if model is None:
            return self.llm_utility
        utility = copy(self.llm_utility)
        utility.model = model
        return utility
