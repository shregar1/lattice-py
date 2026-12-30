"""Expose the public interface of exceptions.api.bad_input.

Import shared names from exceptions.api.bad_input and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.api.bad_input.

Example:
    >>> from exceptions.api.bad_input import IBadInputException
    >>> IBadInputException is not None
    True
"""

from exceptions.api.bad_input.abstraction import IBadInputException

__all__ = ["IBadInputException"]
