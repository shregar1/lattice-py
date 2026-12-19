from typing import Final

from constants.abstraction import IConstant


class Auth(IConstant):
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
        return "Auth"
