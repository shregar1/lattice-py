"""Define the supported values for conditional cache.

Import ConditionalCache from constants.middleware.cache.

Class:
    ConditionalCache: Define the supported values for conditional cache.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.cache import ConditionalCache
    >>> hasattr(ConditionalCache, "MAX_AGE_SECONDS")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class ConditionalCache(IMiddlewareConstant):
    """Define the supported values for conditional cache.

    Attributes:
        MAX_AGE_SECONDS (Final[int]): Named value for max age seconds.
        MAX_ENTRIES (Final[int]): Named value for max entries.
        MAX_BODY_BYTES (Final[int]): Named value for max body bytes.
        PRIVATE_HEADERS (Final[tuple[str, ...]]): Named value for private headers.
        VARY_HEADERS (Final[tuple[str, ...]]): Named value for vary headers.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.cache import ConditionalCache
        >>> hasattr(ConditionalCache, "MAX_AGE_SECONDS")
        True
    """

    MAX_AGE_SECONDS: Final[int] = 60
    MAX_ENTRIES: Final[int] = 500
    MAX_BODY_BYTES: Final[int] = 1024 * 1024
    # A request with any of these is signed in, so its response is never stored.
    PRIVATE_HEADERS: Final[tuple[str, ...]] = ("authorization", "cookie", "x-api-key")
    VARY_HEADERS: Final[tuple[str, ...]] = ("host", "accept", "accept-encoding", "accept-language", "origin")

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
        return "ConditionalCache"
