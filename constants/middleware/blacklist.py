"""Define blacklist middleware constants types.

Import BlacklistType, Blacklist from constants.middleware.blacklist.

Class:
    BlacklistType: Define the supported values for blacklist type.
    Blacklist: Define the supported values for blacklist.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.blacklist import BlacklistType
    >>> hasattr(BlacklistType, "IP")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class BlacklistType(IMiddlewareConstant):
    """Define the supported values for blacklist type.

    Attributes:
        IP (Final[str]): Named value for ip.
        DEVICE (Final[str]): Named value for device.
        USER (Final[str]): Named value for user.
        TENANT (Final[str]): Named value for tenant.
        BEFORE_LOGIN (Final[tuple[str, ...]]): Named value for before login.
        AFTER_LOGIN (Final[tuple[str, ...]]): Named value for after login.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.blacklist import BlacklistType
        >>> hasattr(BlacklistType, "IP")
        True
    """

    IP: Final[str] = "ip"
    DEVICE: Final[str] = "device"
    USER: Final[str] = "user"
    TENANT: Final[str] = "tenant"

    BEFORE_LOGIN: Final[tuple[str, ...]] = (IP, DEVICE)
    AFTER_LOGIN: Final[tuple[str, ...]] = (USER, TENANT)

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
        return "BlacklistType"


class Blacklist(IMiddlewareConstant):
    # A new block takes effect within this time.
    """Define the supported values for blacklist.

    Attributes:
        REFRESH_SECONDS (Final[int]): Named value for refresh seconds.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.blacklist import Blacklist
        >>> hasattr(Blacklist, "REFRESH_SECONDS")
        True
    """

    REFRESH_SECONDS: Final[int] = 30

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
        return "Blacklist"
