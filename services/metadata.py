"""Implement metadata business operations.

Import MetadataService from services.metadata. Resolve the service through its dependency provider before invoking business operations.

Class:
    MetadataService: Implement metadata business operations.

Method:
    None.

Var:
    None.

Example:
    >>> from services.metadata import MetadataService
    >>> from inspect import signature
    >>> 'request' in signature(MetadataService.run).parameters
    True
"""

from fastapi import Depends

from constants.api.definition.metadata import MetadataRequestDTO
from constants.layer.repository import Repository
from dependencies.dto import dto_type
from dependencies.repository import RepositoryDependency
from dtos.response.document.upload import UploadDocumentResponseDTO
from services.abstraction import IRequestService
from services.upload import Records
from utilities.request.context import get_request_context

_RECORDS = Depends(RepositoryDependency(Repository.UPLOAD))


class MetadataService(IRequestService):
    """Implement metadata business operations.

    Attributes:
        records (Records): Records.

    Methods:
        run(request) (UploadDocumentResponseDTO | None): Run the metadata operation.

    Example:
        >>> from services.metadata import MetadataService
        >>> from inspect import signature
        >>> 'request' in signature(MetadataService.run).parameters
        True
    """

    def __init__(self, records: Records = _RECORDS):
        """Initialize MetadataService with records.

        Args:
            records (Records): Records.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.records = records

    async def run(self, request: MetadataRequestDTO) -> UploadDocumentResponseDTO | None:
        """Run the metadata operation.

        Args:
            request (MetadataRequestDTO): Incoming request and its scoped state.

        Returns:
            UploadDocumentResponseDTO | None: Outcome of the metadata service operation.

        Raises:
            None.
        """
        owner = get_request_context("user_urn")
        if not owner:
            return None
        row = await self.records.find_by_urn(str(request.urn))
        if row is None or row.owner != owner or row.tenant_urn != get_request_context("tenant_urn"):
            return None
        return dto_type(UploadDocumentResponseDTO)(
            urn=str(request.urn),
            file_name=row.file_name,
            content_type=row.content_type,
            size_bytes=row.size_bytes,
            created_at=row.created_at,
        )
