import os

from utilities.abstraction import IUtility


def first_env(*names: str, default: str | None = None) -> str | None:
    return next((value for name in names if (value := os.environ.get(name))), default)


class EnvUtility(IUtility):
    def get(self, key: str, default: str | None = None) -> str | None:
        value = os.environ.get(key)
        if value is None or value == "":
            return default
        return value

    def require(self, key: str) -> str:
        value = self.get(key)
        if value is None:
            raise KeyError(f"Required environment variable '{key}' is not set")
        return value

    def get_int(self, key: str, default: int | None = None) -> int | None:
        value = self.get(key)
        if value is None:
            return default
        try:
            return int(value)
        except ValueError as exc:
            raise ValueError(f"Environment variable '{key}' must be an integer, got {value!r}") from exc

    def get_bytes(
        self,
        key: str,
        default: str | bytes | None = None,
        *,
        encoding: str = "utf-8",
    ) -> bytes | None:
        value = self.get(key)
        if value is None:
            if default is None:
                return None
            if isinstance(default, bytes):
                return default
            return default.encode(encoding)
        return value.encode(encoding)

    def get_bool(self, key: str, default: bool = False) -> bool:
        value = self.get(key)
        if value is None:
            return default
        return value.strip().lower() in {"1", "true", "yes", "on"}

    @property
    def entity(self) -> str:
        return "EnvUtility"
