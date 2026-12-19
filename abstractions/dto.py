from abc import ABC, abstractmethod
from typing import Any, Self

from pydantic import BaseModel, ConfigDict


class DTOLayer(BaseModel, ABC):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @classmethod
    def build(cls, **kwargs: Any) -> Self:
        return cls(**kwargs)

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
