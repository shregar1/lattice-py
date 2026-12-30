"""Expose the public interface of tests.scripts.

Use this package to group the tests for scripts.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.scripts.
    test_check_docstrings.py: Check source documentation inventories and diagnostics.

Example:
    None.
"""

from tests.scripts.abstraction import IScriptTest

__all__ = ["IScriptTest"]
