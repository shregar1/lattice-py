"""Expose the public interface of tests.constants.layer.

Use this package to group the tests for layer constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.layer.

Example:
    None.
"""

from tests.constants.layer.abstraction import ILayerConstantTest

__all__ = ["ILayerConstantTest"]
