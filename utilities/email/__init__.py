"""Expose the public interface of utilities.email.

Import shared names from utilities.email and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.email.
    sendgrid.py: Provide reusable send grid email operations.
    smtp.py: Provide reusable SMTP email operations.
    verification.py: Provide verification email utilities operations.

Example:
    >>> from utilities.email import SMTPEmailUtility
    >>> SMTPEmailUtility is not None
    True
"""

from utilities.email.abstraction import IEmailUtility
from utilities.email.sendgrid import SendGridEmailUtility
from utilities.email.smtp import SMTPEmailUtility

__all__ = [
    "IEmailUtility",
    "SMTPEmailUtility",
    "SendGridEmailUtility",
]
