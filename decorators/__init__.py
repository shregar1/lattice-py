"""Expose the public interface of decorators.

Import shared names from decorators and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for decorators.
    api.py: Define API decorator behavior for IDecorator.
    timer.py: Define timer decorator behavior for IDecorator.

Example:
    >>> from decorators import APIDecorator
    >>> APIDecorator is not None
    True
"""

from decorators.abstraction import IDecorator
from decorators.api import APIDecorator, api
from decorators.timer import TimerDecorator, timer

__all__ = ["APIDecorator", "IDecorator", "TimerDecorator", "api", "timer"]
