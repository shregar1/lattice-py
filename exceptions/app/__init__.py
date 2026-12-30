"""Expose the public interface of exceptions.app.

Import shared names from exceptions.app and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.app.
    errors.py: Define errors app exceptions types.

Example:
    >>> from exceptions.app import ApplicationError
    >>> ApplicationError is not None
    True
"""

from exceptions.app.abstraction import IAppException
from exceptions.app.errors import (
    ApplicationError,
    BadGatewayException,
    BadInputException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    PayloadTooLargeException,
    ServiceUnavailableException,
    TooManyRequestsException,
    UnauthorizedException,
    UnprocessableEntityException,
)

__all__ = [
    "ApplicationError",
    "BadGatewayException",
    "BadInputException",
    "ConflictException",
    "ForbiddenException",
    "IAppException",
    "NotFoundException",
    "PayloadTooLargeException",
    "ServiceUnavailableException",
    "TooManyRequestsException",
    "UnauthorizedException",
    "UnprocessableEntityException",
]
