"""Accept a document upload and return its response envelope.

Import UploadController from controllers.api.v1.upload. Register the controller with the API router during application setup.

Class:
    UploadController: Accept a document upload and return its response envelope.

Method:
    None.

Var:
    None.

Example:
    >>> from controllers.api.v1.upload import UploadController
    >>> from inspect import signature
    >>> 'urn' in signature(UploadController.handle).parameters
    True
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends, File, Response, UploadFile

from constants.api.definition import APIDefinition
from constants.api.definition.responses import UPLOAD_KEY
from constants.api.message import APIMessage
from constants.layer.orchestrator import Orchestrator
from controllers.api.v1.abstraction import IV1Controller
from decorators.api import api
from decorators.timer import timer
from dependencies.dto import dto_type
from dependencies.orchestrator import OrchestratorDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from orchestrator.api.v1.upload import UploadOrchestrator
from utilities.request.context import get_request_context

_UPLOAD = Depends(OrchestratorDependency(Orchestrator.UPLOAD))


class UploadController(IV1Controller):
    """Accept a document upload and return its response envelope.

    Attributes:
        upload (UploadOrchestrator): Injected upload orchestrator.

    Methods:
        handle(urn, response, file) (Envelope[UploadDocumentResponseDTO]): Send the validated file to the upload orchestrator and report whether it was replayed.

    Example:
        >>> from controllers.api.v1.upload import UploadController
        >>> from inspect import signature
        >>> 'urn' in signature(UploadController.handle).parameters
        True
    """

    def __init__(self, upload: UploadOrchestrator = _UPLOAD):
        """Initialize UploadController with upload.

        Args:
            upload (UploadOrchestrator): Injected upload orchestrator.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.upload = upload

    @api(APIDefinition.DOCUMENT_UPLOAD)
    @timer("controller")
    async def handle(
        self, urn: UUID, response: Response, file: Annotated[UploadFile, File()]
    ) -> Envelope[UploadDocumentResponseDTO]:
        """Send the validated file to the upload orchestrator and report whether it was replayed.

        Args:
            urn (UUID): Stable resource or transaction identifier.
            response (Response): Response sent to the caller.
            file (UploadFile): File supplied for processing.

        Returns:
            Envelope[UploadDocumentResponseDTO]: Response for the upload endpoint.

        Raises:
            None.
        """
        result = await self.upload.execute(dto_type(UploadDocumentRequestDTO)(urn=urn, file=file))
        if self.idempotency_key:
            response.headers["Idempotency-Replayed"] = str(
                get_request_context("upload_replayed", False)
            ).lower()
        return dto_type(Envelope)[dto_type(UploadDocumentResponseDTO)](
            data=result,
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key=UPLOAD_KEY,
            response_message=APIMessage.DOCUMENT_UPLOADED,
            errors=[],
            timestamp=datetime.now(UTC),
        )
