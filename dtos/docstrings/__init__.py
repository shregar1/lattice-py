"""Expose the four Python documentation formats and their shared parser.

Import shared names from dtos.docstrings and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Parse the ordered sections shared by the four Python docstring formats.
    class_level.py: Define class documentation for public state and behavior.
    file.py: Define the public inventory of a Python source file.
    method.py: Define the documentation contract for Python functions, methods and constructors.
    module.py: Define package documentation for an initializer and its sibling files.

Example:
    >>> from dtos.docstrings import ClassDocstringDTO
    >>> ClassDocstringDTO is not None
    True
"""

from dtos.docstrings.abstraction import IDocstringDTO
from dtos.docstrings.class_level import ClassDocstringDTO
from dtos.docstrings.file import FileDocstringDTO
from dtos.docstrings.method import MethodDocstringDTO
from dtos.docstrings.module import ModuleDocstringDTO

__all__ = [
    "ClassDocstringDTO",
    "FileDocstringDTO",
    "IDocstringDTO",
    "MethodDocstringDTO",
    "ModuleDocstringDTO",
]
