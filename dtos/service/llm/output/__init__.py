"""Expose the public interface of dtos.service.llm.output.

Import shared names from dtos.service.llm.output and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.service.llm.output.
    generate.py: Represent generate text service output data exchanged between layers.

Example:
    >>> from dtos.service.llm.output import GenerateTextServiceOutputDTO
    >>> GenerateTextServiceOutputDTO is not None
    True
"""

from dtos.service.llm.output.abstraction import IOutputLLMServiceDTO
from dtos.service.llm.output.generate import GenerateTextServiceOutputDTO

__all__ = ["GenerateTextServiceOutputDTO", "IOutputLLMServiceDTO"]
