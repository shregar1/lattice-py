"""Expose the public interface of tests.constants.encoding.

Use this package to group the tests for encoding constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.encoding.

Example:
    None.
"""

from tests.constants.encoding.abstraction import IEncodingConstantTest

__all__ = ["IEncodingConstantTest"]
