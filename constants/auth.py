"""Define the supported values for auth.

Import Auth from constants.auth.

Class:
    Auth: Define the supported values for auth.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.auth import Auth
    >>> hasattr(Auth, "SCHEME")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Auth(IConstant):
    """Define the supported values for auth.

    Attributes:
        SCHEME (Final[str]): Named value for scheme.
        OTP_LENGTH (Final[int]): Named value for otp length.
        OTP_EXPIRY_MINUTES (Final[int]): Named value for otp expiry minutes.
        MAX_LOGIN_ATTEMPTS (Final[int]): Named value for max login attempts.
        PASSWORD_MIN_LENGTH (Final[int]): Named value for password min length.
        PASSWORD_MAX_LENGTH (Final[int]): Named value for password max length.
        COMMON_PASSWORDS (Final[frozenset[str]]): Named value for common passwords.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.auth import Auth
        >>> hasattr(Auth, "SCHEME")
        True
    """

    SCHEME: Final[str] = "bearer"
    OTP_LENGTH: Final[int] = 6
    OTP_EXPIRY_MINUTES: Final[int] = 10
    MAX_LOGIN_ATTEMPTS: Final[int] = 5
    PASSWORD_MIN_LENGTH: Final[int] = 12
    PASSWORD_MAX_LENGTH: Final[int] = 255
    COMMON_PASSWORDS: Final[frozenset[str]] = frozenset(
        {
            "000000000000",
            "111111111111",
            "123456789012",
            "1234567890ab",
            "abc123456789",
            "iloveyou1234",
            "letmein12345",
            "password1234",
            "qwerty123456",
            "qwertyuiopas",
            "welcome12345",
        }
    )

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
        return "Auth"
