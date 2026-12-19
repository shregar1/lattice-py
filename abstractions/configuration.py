import threading
from abc import ABC, abstractmethod
from typing import Any, ClassVar, Self

from abstractions.abstraction import ILayer


class ConfigurationLayer(ILayer, ABC):
    _instances: ClassVar[dict[type, Any]] = {}
    _lock: ClassVar[threading.RLock] = threading.RLock()

    def __init__(self, config_path: str | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.config_path = config_path
        self.config = self.load()

    @abstractmethod
    def load(self) -> Any:
        pass

    @abstractmethod
    def validate(self, config: dict[str, Any]) -> Any:
        pass

    @classmethod
    def get_instance(cls) -> Self:
        with cls._lock:
            if cls not in cls._instances:
                cls._instances[cls] = cls()
            return cls._instances[cls]

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
