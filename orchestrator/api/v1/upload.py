"""Coordinate the services needed for upload.

Import UploadOrchestrator from orchestrator.api.v1.upload.

Class:
    UploadOrchestrator: Coordinate the services needed for upload.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.api.v1.upload import UploadOrchestrator
    >>> from inspect import signature
    >>> 'request' in signature(UploadOrchestrator.execute).parameters
    True
"""

from fastapi import Depends

from constants.layer.service import Service
from dependencies.service import ServiceDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from orchestrator.api.v1.abstraction import IV1Orchestrator
from services.upload import UploadService

_SERVICE = Depends(ServiceDependency(Service.UPLOAD))


class UploadOrchestrator(IV1Orchestrator):
    """Coordinate the services needed for upload.

    Attributes:
        service (UploadService): Service responsible for the underlying business operation.

    Methods:
        execute(request) (UploadDocumentResponseDTO): Run the upload operation.

    Example:
        >>> from orchestrator.api.v1.upload import UploadOrchestrator
        >>> from inspect import signature
        >>> 'request' in signature(UploadOrchestrator.execute).parameters
        True
    """

    def __init__(self, service: UploadService = _SERVICE):
        """Initialize UploadOrchestrator with service.

        Args:
            service (UploadService): Service responsible for the underlying business operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.service = service

    async def execute(self, request: UploadDocumentRequestDTO) -> UploadDocumentResponseDTO:
        """Run the upload operation.

        Args:
            request (UploadDocumentRequestDTO): Incoming request and its scoped state.

        Returns:
            UploadDocumentResponseDTO: Outcome of the upload orchestrator operation.

        Raises:
            None.
        """
        return await self.service.run(request)
