"""Expose the public interface of controllers.api.

Import shared names from controllers.api and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for controllers.api.

Example:
    >>> from controllers.api import IAPIController
    >>> IAPIController is not None
    True
"""

from controllers.api.abstraction import IAPIController

__all__ = ["IAPIController"]
