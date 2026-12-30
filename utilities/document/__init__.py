"""Expose the public interface of utilities.document.

Import shared names from utilities.document and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.document.
    claims.py: Reject overlapping keyed uploads before parsing and scanning file bytes.
    image.py: Provide image document utilities operations.
    scanner.py: Scan ephemeral upload bytes through a private clamd Unix socket before publication.
    uploads.py: Provide uploads document utilities operations.

Example:
    >>> from utilities.document import IDocumentUtility
    >>> IDocumentUtility is not None
    True
"""

from utilities.document.abstraction import IDocumentUtility

__all__ = ["IDocumentUtility"]
