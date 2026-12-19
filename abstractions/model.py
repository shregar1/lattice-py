from abc import ABC, abstractmethod
from typing import Any, ClassVar, Self

from pydantic import BaseModel, ConfigDict


class ModelLayer(BaseModel, ABC):
    model_config = ConfigDict(from_attributes=True, extra="forbid", validate_assignment=True)

    __tablename__: ClassVar[str] = ""
    __schema__: ClassVar[str] = "public"

    @classmethod
    def build(cls, **kwargs: Any) -> Self:
        return cls(**kwargs)

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
