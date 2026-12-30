"""Expose the public interface of dtos.service.llm.

Import shared names from dtos.service.llm and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.service.llm.
    model.py: Represent model data exchanged between layers.

Example:
    >>> from dtos.service.llm import GenerateTextServiceInputDTO
    >>> GenerateTextServiceInputDTO is not None
    True
"""

from dtos.service.llm.abstraction import ILLMServiceDTO
from dtos.service.llm.input import GenerateTextServiceInputDTO
from dtos.service.llm.model import ModelDTO
from dtos.service.llm.output import GenerateTextServiceOutputDTO

__all__ = [
    "GenerateTextServiceInputDTO",
    "GenerateTextServiceOutputDTO",
    "ILLMServiceDTO",
    "ModelDTO",
]
