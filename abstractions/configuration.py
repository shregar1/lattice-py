import threading
from abc import ABC, abstractmethod
from typing import Any, ClassVar, Self

from abstractions.abstraction import ILayer


class ConfigurationLayer(ILayer):
    """Common context shared by all configurations."""


class StoredConfigurationLayer(ConfigurationLayer, ABC):
    _instances: ClassVar[dict[type, Any]] = {}
    _lock: ClassVar[threading.RLock] = threading.RLock()

    def __init__(self, config_type: str, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # Such as "auth_jwt" for configs/auth/jwt/config.json.
        self.config_type = config_type
        self.config = self.load()

    def load(self) -> Any:
        from configurations.store import config_store

        return self.validate(config_store.read(self.config_type))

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
