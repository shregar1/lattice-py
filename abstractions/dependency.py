from abc import ABC, abstractmethod
from functools import cache
from typing import Any

from fastapi import Depends

from startup import logger


class DependencyLayer(ABC):
    def __init__(self) -> None:
        self.logger = logger

    @abstractmethod
    def resolve(self, *args: Any, **kwargs: Any) -> Any:
        pass

    @classmethod
    @cache
    def depends(cls) -> Any:
        # Cached per class so FastAPI resolves a shared dependency once per request.
        return Depends(cls().resolve)

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
