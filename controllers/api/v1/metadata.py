"""Handle HTTP requests for metadata.

Import MetadataController from controllers.api.v1.metadata. Register the controller with the API router during application setup.

Class:
    MetadataController: Handle HTTP requests for metadata.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.api.v1.metadata import MetadataController
    >>> from inspect import signature
    >>> 'urn' in signature(MetadataController.handle).parameters
    True
"""

from datetime import UTC, datetime
from uuid import UUID

from fastapi import Depends

from constants.api.definition.metadata import DOCUMENT_METADATA, MetadataRequestDTO
from constants.layer.orchestrator import Orchestrator
from controllers.api.v1.abstraction import IV1Controller
from decorators.api import api
from decorators.timer import timer
from dependencies.dto import dto_type
from dependencies.exception import ExceptionDependency
from dependencies.orchestrator import OrchestratorDependency
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from exceptions.http import NotFoundException
from orchestrator.api.v1.metadata import MetadataOrchestrator
from utilities.request.context import get_request_context

_METADATA = Depends(OrchestratorDependency(Orchestrator.METADATA))


class MetadataController(IV1Controller):
    """Handle HTTP requests for metadata.

    Attributes:
        metadata (MetadataOrchestrator): Additional properties stored with the record.

    Methods:
        handle(urn) (Envelope[UploadDocumentResponseDTO]): Handle the metadata request and return its response.

    Example:
        >>> from controllers.api.v1.metadata import MetadataController
        >>> from inspect import signature
        >>> 'urn' in signature(MetadataController.handle).parameters
        True
    """

    def __init__(self, metadata: MetadataOrchestrator = _METADATA):
        """Initialize MetadataController with metadata.

        Args:
            metadata (MetadataOrchestrator): Additional properties stored with the record.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.metadata = metadata

    @api(DOCUMENT_METADATA)
    @timer("controller")
    async def handle(self, urn: UUID) -> Envelope[UploadDocumentResponseDTO]:
        """Handle the metadata request and return its response.

        Args:
            urn (UUID): Stable resource or transaction identifier.

        Returns:
            Envelope[UploadDocumentResponseDTO]: Response for the metadata endpoint.

        Raises:
            NotFoundException: Document not found.
        """
        result = await self.metadata.execute(dto_type(MetadataRequestDTO)(urn=urn))
        if result is None:
            raise ExceptionDependency.create(NotFoundException, "Document not found")
        return dto_type(Envelope)[dto_type(UploadDocumentResponseDTO)](
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key="DOCUMENT_METADATA_SUCCESS",
            response_message="Document metadata retrieved",
            timestamp=datetime.now(UTC),
            data=result,
            errors=[],
        )
