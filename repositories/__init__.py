"""Expose the public interface of repositories.

Import shared names from repositories and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for repositories.
    backup.py: Manage persistence for backup records.
    blacklist.py: Manage persistence for blacklist records.
    document.py: Define the shared document repository contract.
    local_upload.py: Development store. Only server-generated keys and normalized UUIDs reach disk.
    middleware_log.py: Manage persistence for middleware log records.
    retention.py: Provide retention repositories operations.
    storage_binding.py: Bind one database to one document store, independently of a worker's configuration.
    upload.py: Persist document metadata and coordinate concurrent upload claims.

Example:
    >>> from repositories import IDocumentRepository
    >>> IDocumentRepository is not None
    True
"""

from repositories.abstraction import IRepository, ISQLRepository
from repositories.document import IDocumentRepository

__all__ = ["IDocumentRepository", "IRepository", "ISQLRepository"]
