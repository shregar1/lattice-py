"""Expose the public interface of dtos.service.llm.input.

Import shared names from dtos.service.llm.input and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.service.llm.input.
    generate.py: Represent generate text service input data exchanged between layers.

Example:
    >>> from dtos.service.llm.input import GenerateTextServiceInputDTO
    >>> GenerateTextServiceInputDTO is not None
    True
"""

from dtos.service.llm.input.abstraction import IInputLLMServiceDTO
from dtos.service.llm.input.generate import GenerateTextServiceInputDTO

__all__ = ["GenerateTextServiceInputDTO", "IInputLLMServiceDTO"]
