"""Expose the public interface of exceptions.http.

Import shared names from exceptions.http and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.http.
    column_value.py: Report a column value failure.
    errors.py: Define errors http exceptions types.
    still_in_use.py: Report a still in use failure.

Example:
    >>> from exceptions.http import BadGatewayException
    >>> BadGatewayException is not None
    True
"""

from exceptions.http.abstraction import IHTTPException
from exceptions.http.column_value import ColumnValueException
from exceptions.http.errors import (
    BadGatewayException,
    BadInputException,
    ConflictException,
    ForbiddenException,
    HTTPException,
    NotFoundException,
    PayloadTooLargeException,
    ServiceUnavailableException,
    TooManyRequestsException,
    UnauthorizedException,
    UnprocessableEntityException,
)
from exceptions.http.still_in_use import StillInUseException

__all__ = [
    "BadGatewayException",
    "BadInputException",
    "ColumnValueException",
    "ConflictException",
    "ForbiddenException",
    "HTTPException",
    "IHTTPException",
    "NotFoundException",
    "PayloadTooLargeException",
    "ServiceUnavailableException",
    "StillInUseException",
    "TooManyRequestsException",
    "UnauthorizedException",
    "UnprocessableEntityException",
]
