"""Define class documentation for public state and behavior.

Import ClassDocstringDTO from dtos.docstrings.class_level.

Class:
    ClassDocstringDTO: Describe the public attributes and callable interface of a class.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.docstrings.class_level import ClassDocstringDTO
    >>> 'attributes' in ClassDocstringDTO.model_fields
    True
"""

from pydantic import Field

from dtos.docstrings.abstraction import Entries, IDocstringDTO, Text


class ClassDocstringDTO(IDocstringDTO):
    """Describe the public attributes and callable interface of a class.

    Attributes:
        attributes (Entries): Public attribute names and types mapped to their meanings.
        methods (Entries): Callable signatures and return types mapped to their behavior.
        example (Text | None): Python doctest demonstrating the public interface.

    Methods:
        None.

    Example:
        >>> from dtos.docstrings.class_level import ClassDocstringDTO
        >>> 'attributes' in ClassDocstringDTO.model_fields
        True
    """

    attributes: Entries = Field(alias="Attributes")
    methods: Entries = Field(alias="Methods")
    example: Text | None = Field(alias="Example")
