"""Expose the public interface of tests.constants.api.definition.

Use this package to group the tests for definition constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.api.definition.

Example:
    None.
"""

from tests.constants.api.definition.abstraction import IDefinitionConstantTest

__all__ = ["IDefinitionConstantTest"]
