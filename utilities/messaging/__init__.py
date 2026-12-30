"""Expose the public interface of utilities.messaging.

Import shared names from utilities.messaging and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.messaging.
    slack.py: Provide reusable slack messaging operations.
    sms.py: Provide reusable SMS operations.
    teams.py: Provide reusable teams messaging operations.
    telegram.py: Provide reusable telegram messaging operations.
    whatsapp.py: Provide reusable whats app messaging operations.

Example:
    >>> from utilities.messaging import SlackMessagingUtility
    >>> SlackMessagingUtility is not None
    True
"""

from utilities.messaging.abstraction import IMessagingUtility
from utilities.messaging.slack import SlackMessagingUtility
from utilities.messaging.teams import TeamsMessagingUtility
from utilities.messaging.telegram import TelegramMessagingUtility
from utilities.messaging.whatsapp import WhatsAppMessagingUtility

__all__ = [
    "IMessagingUtility",
    "SlackMessagingUtility",
    "TeamsMessagingUtility",
    "TelegramMessagingUtility",
    "WhatsAppMessagingUtility",
]
