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
    def __init__(self) -> None:
        self._lock = Lock()
        self._entries: dict[str, Any] | None = None
        self._client: Any = None
        self._files: dict[str, Path] = {}

    @staticmethod
    def url() -> str | None:
        return first_env(MongoSetting.URL)

    @staticmethod
    def database() -> str:
        return first_env(MongoSetting.DATABASE, default=MongoSetting.DEFAULT_DATABASE)

    @staticmethod
    def directory() -> Path:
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
        folders = path.relative_to(ConfigStore.directory()).parts[:-1]
        return "_".join([*folders, *([] if path.stem == "config" else [path.stem])])

    @staticmethod
    def files() -> list[Path]:
        return sorted(ConfigStore.directory().rglob("*.json"))

    def read(self, config_type: str, default: Any = _REQUIRED) -> Any:
        config = self._from_mongo(config_type) if self.url() else self._from_file(config_type)
        if config is not None:
            return config
        if default is not _REQUIRED:
            return default
        raise RuntimeError(f"Config {config_type} is missing")

    def _from_mongo(self, config_type: str) -> Any:
        with self._lock:
            if self._entries is None:
                self._entries = self.load()
        return deepcopy(self._entries.get(config_type))

    def _from_file(self, config_type: str) -> Any:
        if not self._files:
            paths = self.files()
            mapping = {self.config_type(path): path for path in paths}
            if len(mapping) != len(paths):
                raise RuntimeError("Multiple files map to the same config type")
            self._files = mapping
        path = self._files.get(config_type)
        return None if path is None else json.loads(path.read_text(encoding="utf-8"))

    def load(self) -> dict[str, Any]:
        try:
            return {entry["config_type"]: entry["config"] for entry in self._collection().find({})}
        except (PyMongoError, KeyError, ValueError, TypeError) as exc:
            # The original message can contain the address and login of MongoDB.
            raise RuntimeError(f"The config collection could not be read: {type(exc).__name__}") from None

    def save(self, config_type: str, config: Any) -> None:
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
        if self._client is None:
            self._client = MongoClient(self.url(), serverSelectionTimeoutMS=MongoSetting.TIMEOUT_MS)
        return self._client[self.database()][MongoCollection.CONFIG]


config_store = ConfigStore()
