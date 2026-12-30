"""Define the common interface for dtos.service.llm.output.

Extend IOutputLLMServiceDTO when adding implementations to dtos.service.llm.output.

Class:
    IOutputLLMServiceDTO: Define the shared output LLM service DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.output.abstraction import IOutputLLMServiceDTO
    >>> IOutputLLMServiceDTO.__name__
    'IOutputLLMServiceDTO'
"""

from dtos.service.llm.abstraction import ILLMServiceDTO


class IOutputLLMServiceDTO(ILLMServiceDTO):
    """Define the shared output LLM service DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.output.abstraction import IOutputLLMServiceDTO
        >>> IOutputLLMServiceDTO.__name__
        'IOutputLLMServiceDTO'
    """
