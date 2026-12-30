"""Define package documentation for an initializer and its sibling files.

Import ModuleDocstringDTO from dtos.docstrings.module.

Class:
    ModuleDocstringDTO: Describe a package through the files directly inside it and a usage example.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.docstrings.module import ModuleDocstringDTO
    >>> 'description' in ModuleDocstringDTO.model_fields
    True
"""

from pydantic import Field

from dtos.docstrings.abstraction import Entries, IDocstringDTO, Text


class ModuleDocstringDTO(IDocstringDTO):
    """Describe a package through the files directly inside it and a usage example.

    Attributes:
        description (Text): Additional context and usage guidance.
        files (Entries): Sibling filenames mapped to their responsibilities.
        example (Text | None): Python doctest demonstrating the public interface.

    Methods:
        None.

    Example:
        >>> from dtos.docstrings.module import ModuleDocstringDTO
        >>> 'description' in ModuleDocstringDTO.model_fields
        True
    """

    description: Text
    files: Entries = Field(alias="File", min_length=1)
    example: Text | None = Field(alias="Example")
