"""Define the supported values for feature.

Import Feature from constants.feature.

Class:
    Feature: Define the supported values for feature.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.feature import Feature
    >>> hasattr(Feature, "SERVER")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Feature(IConstant):
    # The app does not start without these.
    """Define the supported values for feature.

    Attributes:
        SERVER (Final[str]): Named value for server.
        SETTINGS (Final[str]): Named value for settings.
        CACHE (Final[str]): Named value for cache.
        EMAIL (Final[str]): Named value for email.
        MONGO (Final[str]): Named value for mongo.
        QUEUE (Final[str]): Named value for queue.
        RAZORPAY (Final[str]): Named value for razorpay.
        SLACK (Final[str]): Named value for slack.
        SMS (Final[str]): Named value for sms.
        STORAGE (Final[str]): Named value for storage.
        STRIPE (Final[str]): Named value for stripe.
        TEAMS (Final[str]): Named value for teams.
        TELEGRAM (Final[str]): Named value for telegram.
        WHATSAPP (Final[str]): Named value for whatsapp.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.feature import Feature
        >>> hasattr(Feature, "SERVER")
        True
    """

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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "Feature"
