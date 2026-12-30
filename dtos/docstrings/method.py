"""Define the documentation contract for Python functions, methods and constructors.

Import MethodDocstringDTO from dtos.docstrings.method.

Class:
    MethodDocstringDTO: Capture documented parameters, the return contract and expected exceptions.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.docstrings.method import MethodDocstringDTO
    >>> 'args' in MethodDocstringDTO.model_fields
    True
"""

from pydantic import Field

from dtos.docstrings.abstraction import Entries, IDocstringDTO, Text


class MethodDocstringDTO(IDocstringDTO):
    """Capture documented parameters, the return contract and expected exceptions.

    Attributes:
        args (Entries): Parameter names and types mapped to their meanings.
        returns (Text | None): Return type and value description, or None for no result.
        raises (Entries): Exception types mapped to the conditions that cause them.

    Methods:
        None.

    Example:
        >>> from dtos.docstrings.method import MethodDocstringDTO
        >>> 'args' in MethodDocstringDTO.model_fields
        True
    """

    args: Entries = Field(alias="Args")
    returns: Text | None = Field(alias="Returns")
    raises: Entries = Field(alias="Raises")
