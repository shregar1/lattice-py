"""Define the shared page request DTO contract.

Import IPageRequestDTO from dtos.request.page.

Class:
    IPageRequestDTO: Define the shared page request DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.request.page import IPageRequestDTO
    >>> hasattr(IPageRequestDTO, "MAX_LIMIT")
    True
"""

from typing import ClassVar

from pydantic import Field

from dtos.request.abstraction import IRequestDTO


class IPageRequestDTO(IRequestDTO):
    """Define the shared page request DTO contract.

    Attributes:
        MAX_LIMIT (ClassVar[int]): Named value for max limit.
        limit (int): Records to return, newest first.
        offset (int): Records to skip before the first one returned.

    Methods:
        None.

    Example:
        >>> from dtos.request.page import IPageRequestDTO
        >>> hasattr(IPageRequestDTO, "MAX_LIMIT")
        True
    """

    MAX_LIMIT: ClassVar[int] = 100

    limit: int = Field(default=20, ge=1, le=MAX_LIMIT, description="Records to return, newest first")
    offset: int = Field(default=0, ge=0, description="Records to skip before the first one returned")
