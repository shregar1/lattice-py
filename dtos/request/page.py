from typing import ClassVar

from pydantic import Field

from dtos.request.abstraction import IRequestDTO


class IPageRequestDTO(IRequestDTO):
    MAX_LIMIT: ClassVar[int] = 100

    limit: int = Field(default=20, ge=1, le=MAX_LIMIT, description="Records to return, newest first")
    offset: int = Field(default=0, ge=0, description="Records to skip before the first one returned")
