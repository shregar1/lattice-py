"""Expose the public interface of controllers.api.v1.

Import shared names from controllers.api.v1 and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for controllers.api.v1.
    metadata.py: Handle HTTP requests for metadata.
    upload.py: Accept a document upload and return its response envelope.

Example:
    >>> from controllers.api.v1 import IV1Controller
    >>> IV1Controller is not None
    True
"""

from controllers.api.v1.abstraction import IV1Controller

__all__ = ["IV1Controller"]
