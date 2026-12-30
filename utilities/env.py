"""Provide reusable env operations.

Import EnvUtility, first_env from utilities.env.

Class:
    EnvUtility: Provide reusable env operations.

Method:
    first_env(*names, default=None) (str | None): Return first env.

Var:
    None.

Example:
    >>> from utilities.env import EnvUtility
    >>> from inspect import signature
    >>> 'key' in signature(EnvUtility.get).parameters
    True
"""

import os

from utilities.abstraction import IUtility


def first_env(*names: str, default: str | None = None) -> str | None:
    """Return first env.

    Args:
        names (str): Names.
        default (str | None): Fallback when no explicit value is supplied.

    Returns:
        str | None: First env result.

    Raises:
        None.
    """
    return next((value for name in names if (value := os.environ.get(name))), default)


class EnvUtility(IUtility):
    """Provide reusable env operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        get(key, default=None) (str | None): Get env utility.
        require(key) (str): Require env utility.
        get_int(key, default=None) (int | None): Get int.
        get_bytes(key, default=None, *, encoding='utf-8') (bytes | None): Get bytes.
        get_bool(key, default=False) (bool): Get bool.

    Example:
        >>> from utilities.env import EnvUtility
        >>> from inspect import signature
        >>> 'key' in signature(EnvUtility.get).parameters
        True
    """

    def get(self, key: str, default: str | None = None) -> str | None:
        """Get env utility.

        Args:
            key (str): Lookup key for the requested entry.
            default (str | None): Fallback when no explicit value is supplied.

        Returns:
            str | None: Get result for EnvUtility.

        Raises:
            None.
        """
        value = os.environ.get(key)
        if value is None or value == "":
            return default
        return value

    def require(self, key: str) -> str:
        """Require env utility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str: Value returned to the caller.

        Raises:
            KeyError: Required environment variable 'key' is not set.
        """
        value = self.get(key)
        if value is None:
            raise KeyError(f"Required environment variable '{key}' is not set")
        return value

    def get_int(self, key: str, default: int | None = None) -> int | None:
        """Get int.

        Args:
            key (str): Lookup key for the requested entry.
            default (int | None): Fallback when no explicit value is supplied.

        Returns:
            int | None: Int returned to the caller.

        Raises:
            ValueError: Environment variable 'key' must be an integer, got value.
        """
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
        """Get bytes.

        Args:
            key (str): Lookup key for the requested entry.
            default (str | bytes | None): Fallback when no explicit value is supplied.
            encoding (str): Encoding.

        Returns:
            bytes | None: Bytes returned to the caller.

        Raises:
            None.
        """
        value = self.get(key)
        if value is None:
            if default is None:
                return None
            if isinstance(default, bytes):
                return default
            return default.encode(encoding)
        return value.encode(encoding)

    def get_bool(self, key: str, default: bool = False) -> bool:
        """Get bool.

        Args:
            key (str): Lookup key for the requested entry.
            default (bool): Fallback when no explicit value is supplied.

        Returns:
            bool: Bool returned to the caller.

        Raises:
            None.
        """
        value = self.get(key)
        if value is None:
            return default
        return value.strip().lower() in {"1", "true", "yes", "on"}

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "EnvUtility"
