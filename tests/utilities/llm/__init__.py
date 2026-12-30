"""Expose the public interface of tests.utilities.llm.

Use this package to group the tests for llm utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.llm.

Example:
    None.
"""

from tests.utilities.llm.abstraction import ILLMUtilityTest

__all__ = ["ILLMUtilityTest"]
