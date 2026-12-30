"""Expose the public interface of constants.exception.

Import shared names from constants.exception and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.exception.
    key.py: Define the supported values for exception key.
    message.py: Define the supported values for exception message.

Example:
    >>> from constants.exception import ExceptionKey
    >>> ExceptionKey is not None
    True
"""

from constants.exception.abstraction import IExceptionConstant
from constants.exception.key import ExceptionKey
from constants.exception.message import ExceptionMessage

__all__ = ["ExceptionKey", "ExceptionMessage", "IExceptionConstant"]
