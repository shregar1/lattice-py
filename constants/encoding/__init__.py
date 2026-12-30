"""Expose the public interface of constants.encoding.

Import shared names from constants.encoding and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.encoding.
    content_encoding.py: Define the supported values for content encoding.
    encoding.py: Define the supported values for encoding.

Example:
    >>> from constants.encoding import IEncodingConstant
    >>> IEncodingConstant is not None
    True
"""

from constants.encoding.abstraction import IEncodingConstant

__all__ = ["IEncodingConstant"]
