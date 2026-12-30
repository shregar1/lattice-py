"""Expose the public interface of tests.dtos.docstrings.

Run these tests to check parsing, provider resolution and rejection of malformed documentation.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.docstrings.
    test_class.py: Test parsing and validation of class docstrings.
    test_file.py: Test parsing and validation of file docstrings.
    test_method.py: Test parsing and validation of method docstrings.
    test_module.py: Test parsing and validation of module docstrings.

Example:
    None.
"""

from tests.dtos.docstrings.abstraction import IDocstringDTOTest

__all__ = ["IDocstringDTOTest"]
