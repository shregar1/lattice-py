"""Define the common interface for dtos.service.llm.

Extend ILLMServiceDTO when adding implementations to dtos.service.llm.

Class:
    ILLMServiceDTO: Define the shared LLM service DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.llm.abstraction import ILLMServiceDTO
    >>> isinstance(ILLMServiceDTO.entity, property)
    True
"""

from dtos.service.abstraction import IServiceDTO


class ILLMServiceDTO(IServiceDTO):
    """Define the shared LLM service DTO contract.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.service.llm.abstraction import ILLMServiceDTO
        >>> isinstance(ILLMServiceDTO.entity, property)
        True
    """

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
        return type(self).__name__
