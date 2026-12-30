"""Define the common interface for dtos.service.llm.input.

Extend IInputLLMServiceDTO when adding implementations to dtos.service.llm.input.

Class:
    IInputLLMServiceDTO: Define the shared input LLM service DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.input.abstraction import IInputLLMServiceDTO
    >>> IInputLLMServiceDTO.__name__
    'IInputLLMServiceDTO'
"""

from dtos.service.llm.abstraction import ILLMServiceDTO


class IInputLLMServiceDTO(ILLMServiceDTO):
    """Define the shared input LLM service DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.input.abstraction import IInputLLMServiceDTO
        >>> IInputLLMServiceDTO.__name__
        'IInputLLMServiceDTO'
    """
