"""Expose the public interface of models.

Import shared names from models and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for models.
    blacklist.py: Represent the stored fields of a blacklist record.
    document.py: Represent the stored fields of a document record.
    fields.py: Define fields models types.
    middleware_log.py: Declare middleware log models values.

Example:
    >>> from models import IModel
    >>> IModel is not None
    True
"""

from models.abstraction import IModel

__all__ = ["IModel"]
