"""Define config store behavior for IConfiguration.

Import ConfigStore, ROOT, FOLDER from configurations.store.

Class:
    ConfigStore: Define config store behavior for IConfiguration.

Method:
    None.

Var:
    ROOT (Any): Named value for root.
    FOLDER (str): Named value for folder.
    config_store (ConfigStore): Config store.

Example:
    >>> from configurations.store import ConfigStore
    >>> callable(ConfigStore.url)
    True
"""

import json
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Any

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from configurations.abstraction import IConfiguration
from constants.mongo import MongoCollection, MongoSetting
from utilities.env import first_env

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "configs"
_REQUIRED = object()


# Configs come from the "config" collection once MONGO_URL is set, and from the files until then.
# They are read once, so a change needs a restart.
class ConfigStore(IConfiguration):
    """Define config store behavior for IConfiguration.

    Attributes:
        None.

    Methods:
        url() (str | None): Return url for ConfigStore.
        database() (str): Return database for ConfigStore.
        directory() (Path): Return directory for ConfigStore.
        config_type(path) (str): Return config type for ConfigStore.
        files() (list[Path]): Return files for ConfigStore.
        read(config_type, default=...) (Any): Read config store.
        load() (dict[str, Any]): Load config store.
        save(config_type, config) (None): Save config store.

    Example:
        >>> from configurations.store import ConfigStore
        >>> callable(ConfigStore.url)
        True
    """

    def __init__(self) -> None:
        """Initialize ConfigStore.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self._lock = Lock()
        self._entries: dict[str, Any] | None = None
        self._client: Any = None
        self._files: dict[str, Path] = {}

    @staticmethod
    def url() -> str | None:
        """Return url for ConfigStore.

        Args:
            None.

        Returns:
            str | None: Url result for ConfigStore.

        Raises:
            None.
        """
        return first_env(MongoSetting.URL)

    @staticmethod
    def database() -> str:
        """Return database for ConfigStore.

        Args:
            None.

        Returns:
            str: Database result for ConfigStore.

        Raises:
            None.
        """
        return first_env(MongoSetting.DATABASE, default=MongoSetting.DEFAULT_DATABASE)

    @staticmethod
    def directory() -> Path:
        """Return directory for ConfigStore.

        Args:
            None.

        Returns:
            Path: Directory result for ConfigStore.

        Raises:
            RuntimeError: LATTICE_CONFIG_DIR must point to an existing directory.
        """
        external = first_env("LATTICE_CONFIG_DIR")
        if not external:
            return ROOT / FOLDER
        root = Path(external).expanduser().resolve()
        if not root.is_dir():
            raise RuntimeError("LATTICE_CONFIG_DIR must point to an existing directory")
        return root

    @staticmethod
    def config_type(path: Path) -> str:
        # "configs/database/mongo/config.json" is "database_mongo",
        # and "configs/storage/supabase.json" is "storage_supabase".
        """Return config type for ConfigStore.

        Args:
            path (Path): Location of the target resource.

        Returns:
            str: Config type result for ConfigStore.

        Raises:
            None.
        """
        folders = path.relative_to(ConfigStore.directory()).parts[:-1]
        return "_".join([*folders, *([] if path.stem == "config" else [path.stem])])

    @staticmethod
    def files() -> list[Path]:
        """Return files for ConfigStore.

        Args:
            None.

        Returns:
            list[Path]: Files result for ConfigStore.

        Raises:
            None.
        """
        return sorted(ConfigStore.directory().rglob("*.json"))

    def read(self, config_type: str, default: Any = _REQUIRED) -> Any:
        """Read config store.

        Args:
            config_type (str): Config type.
            default (Any): Fallback when no explicit value is supplied.

        Returns:
            Any: Read result for ConfigStore.

        Raises:
            RuntimeError: Config config type is missing.
        """
        config = self._from_mongo(config_type) if self.url() else self._from_file(config_type)
        if config is not None:
            return config
        if default is not _REQUIRED:
            return default
        raise RuntimeError(f"Config {config_type} is missing")

    def _from_mongo(self, config_type: str) -> Any:
        """Return from mongo for ConfigStore.

        Args:
            config_type (str): Config type.

        Returns:
            Any: From mongo result for ConfigStore.

        Raises:
            None.
        """
        with self._lock:
            if self._entries is None:
                self._entries = self.load()
        return deepcopy(self._entries.get(config_type))

    def _from_file(self, config_type: str) -> Any:
        """Return from file for ConfigStore.

        Args:
            config_type (str): Config type.

        Returns:
            Any: From file result for ConfigStore.

        Raises:
            RuntimeError: Multiple files map to the same config type.
        """
        if not self._files:
            paths = self.files()
            mapping = {self.config_type(path): path for path in paths}
            if len(mapping) != len(paths):
                raise RuntimeError("Multiple files map to the same config type")
            self._files = mapping
        path = self._files.get(config_type)
        return None if path is None else json.loads(path.read_text(encoding="utf-8"))

    def load(self) -> dict[str, Any]:
        """Load config store.

        Args:
            None.

        Returns:
            dict[str, Any]: Load result for ConfigStore.

        Raises:
            RuntimeError: The config collection could not be read: type(exc). name.
        """
        try:
            return {entry["config_type"]: entry["config"] for entry in self._collection().find({})}
        except (PyMongoError, KeyError, ValueError, TypeError) as exc:
            # The original message can contain the address and login of MongoDB.
            raise RuntimeError(f"The config collection could not be read: {type(exc).__name__}") from None

    def save(self, config_type: str, config: Any) -> None:
        """Save config store.

        Args:
            config_type (str): Config type.
            config (Any): Settings used to initialize the component.

        Returns:
            None.

        Raises:
            None.
        """
        collection = self._collection()
        collection.create_index("config_type", unique=True)
        collection.replace_one(
            {"config_type": config_type},
            {
                "config_type": config_type,
                "config": config,
                "updated_at": datetime.now(UTC),
            },
            upsert=True,
        )

    def _collection(self) -> Any:
        """Return collection for ConfigStore.

        Args:
            None.

        Returns:
            Any: Collection result for ConfigStore.

        Raises:
            None.
        """
        if self._client is None:
            self._client = MongoClient(self.url(), serverSelectionTimeoutMS=MongoSetting.TIMEOUT_MS)
        return self._client[self.database()][MongoCollection.CONFIG]


config_store = ConfigStore()
