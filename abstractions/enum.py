from abc import abstractmethod
from enum import Enum
from typing import Any


class EnumLayer(Enum):
    @classmethod
    def values(cls) -> list[Any]:
        return [member.value for member in cls]

    @classmethod
    def labels(cls) -> list[str]:
        return [member.name for member in cls]

    @classmethod
    def has_value(cls, value: Any) -> bool:
        return value in cls.values()

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
