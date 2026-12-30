"""Define the common interface for services.llm.

Extend ILLMClientService when adding implementations to services.llm.

Class:
    ILLMClientService: Define the shared LLM client service contract.

Method:
    None.

Var:
    None.

Example:
    >>> from services.llm.abstraction import ILLMClientService
    >>> from inspect import signature
    >>> 'request' in signature(ILLMClientService.run).parameters
    True
"""

from abc import abstractmethod
from copy import copy
from typing import Any

from dependencies.dto import dto_type
from dtos.service.llm import GenerateTextServiceInputDTO, GenerateTextServiceOutputDTO
from services.abstraction import IRequestService
from utilities.llm.abstraction import ILLMUtility


# A client for one provider. The utility knows how to call it; a child says which utility.
class ILLMClientService(IRequestService):
    """Define the shared LLM client service contract.

    Attributes:
        llm_utility (ILLMUtility): Injected ILLM utility.
        provider (str): Provider.

    Methods:
        run(request) (GenerateTextServiceOutputDTO): Run the ILLM client operation.

    Example:
        >>> from services.llm.abstraction import ILLMClientService
        >>> from inspect import signature
        >>> 'request' in signature(ILLMClientService.run).parameters
        True
    """

    def __init__(self, llm_utility: ILLMUtility, *args: Any, **kwargs: Any) -> None:
        """Initialize ILLMClientService with llm_utility, args, kwargs.

        Args:
            llm_utility (ILLMUtility): Injected ILLM utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.llm_utility = llm_utility

    # The name in LLMProvider.
    @property
    @abstractmethod
    def provider(self) -> str:
        """Return provider for ILLMClientService.

        Args:
            None.

        Returns:
            str: Provider result for ILLMClientService.

        Raises:
            None.
        """

    async def run(self, request: GenerateTextServiceInputDTO) -> GenerateTextServiceOutputDTO:
        """Run the ILLM client operation.

        Args:
            request (GenerateTextServiceInputDTO): Incoming request and its scoped state.

        Returns:
            GenerateTextServiceOutputDTO: Outcome of the ILLM client service operation.

        Raises:
            None.
        """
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
        return dto_type(GenerateTextServiceOutputDTO)(
            text=response.text,
            data=utility.json_data(response, request.response_schema) if wants_json else None,
            provider=self.provider,
            model=response.model,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
        )

    # The utility can be shared within a request, so another model gets its own copy.
    def _utility(self, model: str | None) -> ILLMUtility:
        """Return utility for ILLMClientService.

        Args:
            model (str | None): Model type used to represent stored records.

        Returns:
            ILLMUtility: Utility result for ILLMClientService.

        Raises:
            None.
        """
        if model is None:
            return self.llm_utility
        utility = copy(self.llm_utility)
        utility.model = model
        return utility
