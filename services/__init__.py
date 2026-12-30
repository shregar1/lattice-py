"""Expose the public interface of services.

Import shared names from services and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for services.
    metadata.py: Implement metadata business operations.
    readiness.py: Determine whether the dependencies required to serve requests are available.
    staff_access.py: Persist each private read before the response can leave the application.
    transaction_log.py: Define transaction log writer behavior for IService.
    upload.py: Define upload services types.

Example:
    >>> from services import IRequestService
    >>> IRequestService is not None
    True
"""

from services.abstraction import IRequestService, IService

__all__ = ["IRequestService", "IService"]
