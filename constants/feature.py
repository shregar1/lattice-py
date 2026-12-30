from typing import Final

from constants.abstraction import IConstant


class Feature(IConstant):
    # The app does not start without these.
    SERVER: Final[str] = "server"
    SETTINGS: Final[str] = "settings"
    # These stay off until they are set up.
    CACHE: Final[str] = "cache"
    EMAIL: Final[str] = "email"
    MONGO: Final[str] = "mongo"
    QUEUE: Final[str] = "queue"
    RAZORPAY: Final[str] = "razorpay"
    SLACK: Final[str] = "slack"
    SMS: Final[str] = "sms"
    STORAGE: Final[str] = "storage"
    STRIPE: Final[str] = "stripe"
    TEAMS: Final[str] = "teams"
    TELEGRAM: Final[str] = "telegram"
    WHATSAPP: Final[str] = "whatsapp"

    @property
    def entity(self) -> str:
        return "Feature"
