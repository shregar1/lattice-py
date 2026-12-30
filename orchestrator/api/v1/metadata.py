"""Coordinate the services needed for metadata.

Import MetadataOrchestrator from orchestrator.api.v1.metadata.

Class:
    MetadataOrchestrator: Coordinate the services needed for metadata.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.api.v1.metadata import MetadataOrchestrator
    >>> from inspect import signature
    >>> 'request' in signature(MetadataOrchestrator.execute).parameters
    True
"""

from fastapi import Depends

from constants.api.definition.metadata import MetadataRequestDTO
from constants.layer.service import Service
from dependencies.service import ServiceDependency
from dtos.response.document.upload import UploadDocumentResponseDTO
from orchestrator.api.v1.abstraction import IV1Orchestrator
from services.metadata import MetadataService

_SERVICE = Depends(ServiceDependency(Service.METADATA))


class MetadataOrchestrator(IV1Orchestrator):
    """Coordinate the services needed for metadata.

    Attributes:
        service (MetadataService): Service responsible for the underlying business operation.

    Methods:
        execute(request) (UploadDocumentResponseDTO | None): Run the metadata operation.

    Example:
        >>> from orchestrator.api.v1.metadata import MetadataOrchestrator
        >>> from inspect import signature
        >>> 'request' in signature(MetadataOrchestrator.execute).parameters
        True
    """

    def __init__(self, service: MetadataService = _SERVICE):
        """Initialize MetadataOrchestrator with service.

        Args:
            service (MetadataService): Service responsible for the underlying business operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.service = service

    async def execute(self, request: MetadataRequestDTO) -> UploadDocumentResponseDTO | None:
        """Run the metadata operation.

        Args:
            request (MetadataRequestDTO): Incoming request and its scoped state.

        Returns:
            UploadDocumentResponseDTO | None: Outcome of the metadata orchestrator operation.

        Raises:
            None.
        """
        return await self.service.run(request)
