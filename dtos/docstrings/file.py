"""Define the public inventory of a Python source file.

Import FileDocstringDTO from dtos.docstrings.file.

Class:
    FileDocstringDTO: Capture the classes, functions and named values defined by a Python file.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.docstrings.file import FileDocstringDTO
    >>> 'description' in FileDocstringDTO.model_fields
    True
"""

from pydantic import Field

from dtos.docstrings.abstraction import Entries, IDocstringDTO, Text


class FileDocstringDTO(IDocstringDTO):
    """Capture the classes, functions and named values defined by a Python file.

    Attributes:
        description (Text): Additional context and usage guidance.
        classes (Entries): Public class names mapped to their responsibilities.
        methods (Entries): Callable signatures and return types mapped to their behavior.
        variables (Entries): Module variables and constants mapped to their meanings.
        example (Text | None): Python doctest demonstrating the public interface.

    Methods:
        None.

    Example:
        >>> from dtos.docstrings.file import FileDocstringDTO
        >>> 'description' in FileDocstringDTO.model_fields
        True
    """

    description: Text
    classes: Entries = Field(alias="Class")
    methods: Entries = Field(alias="Method")
    variables: Entries = Field(alias="Var")
    example: Text | None = Field(alias="Example")
