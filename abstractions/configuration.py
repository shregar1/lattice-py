"""Define configuration abstractions types.

Import ConfigurationLayer, StoredConfigurationLayer from abstractions.configuration.

Class:
    ConfigurationLayer: Common context shared by all configurations.
    StoredConfigurationLayer: Provide common behavior for the stored configuration layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.configuration import ConfigurationLayer
    >>> ConfigurationLayer.__name__
    'ConfigurationLayer'
"""

import threading
from abc import ABC, abstractmethod
from typing import Any, ClassVar, Self

from abstractions.abstraction import ILayer


class ConfigurationLayer(ILayer):
    """Common context shared by all configurations.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.configuration import ConfigurationLayer
        >>> ConfigurationLayer.__name__
        'ConfigurationLayer'
    """


class StoredConfigurationLayer(ConfigurationLayer, ABC):
    """Provide common behavior for the stored configuration layer.

    Attributes:
        config_type (str): Config type.
        config (Any): Settings used to initialize the component.
        entity (str): Name used to identify the component within its layer.

    Methods:
        load() (Any): Load stored configuration layer.
        validate(config) (Any): Validate stored configuration layer.
        get_instance() (Self): Construct the registered implementation with the resolved dependencies.

    Example:
        >>> from abstractions.configuration import StoredConfigurationLayer
        >>> callable(StoredConfigurationLayer.load)
        True
    """

    _instances: ClassVar[dict[type, Any]] = {}
    _lock: ClassVar[threading.RLock] = threading.RLock()

    def __init__(self, config_type: str, *args: Any, **kwargs: Any) -> None:
        """Initialize StoredConfigurationLayer with config_type, args, kwargs.

        Args:
            config_type (str): Config type.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        # Such as "auth_jwt" for configs/auth/jwt/config.json.
        self.config_type = config_type
        self.config = self.load()

    def load(self) -> Any:
        """Load stored configuration layer.

        Args:
            None.

        Returns:
            Any: Load result for StoredConfigurationLayer.

        Raises:
            None.
        """
        from configurations.store import config_store

        return self.validate(config_store.read(self.config_type))

    @abstractmethod
    def validate(self, config: dict[str, Any]) -> Any:
        """Validate stored configuration layer.

        Args:
            config (dict[str, Any]): Settings used to initialize the component.

        Returns:
            Any: Validate result for StoredConfigurationLayer.

        Raises:
            None.
        """

    @classmethod
    def get_instance(cls) -> Self:
        """Construct the registered implementation with the resolved dependencies.

        Args:
            None.

        Returns:
            Self: New instance of the registered implementation.

        Raises:
            None.
        """
        with cls._lock:
            if cls not in cls._instances:
                cls._instances[cls] = cls()
            return cls._instances[cls]

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
