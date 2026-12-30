"""Represent the stored fields of a document record.

Import Document from models.document.

Class:
    Document: Represent the stored fields of a document record.

Method:
    None.

Var:
    None.

Example:
    >>> from models.document import Document
    >>> Document.__name__
    'Document'
"""

from datetime import datetime
from uuid import UUID

from constants.db.limit import DBLimit
from models.abstraction import IModel
from models.fields import IntegerField, StringField, UUIDField


class Document(IModel):
    """Represent the stored fields of a document record.

    Attributes:
        id (int): Id.
        urn (UUID): Stable resource or transaction identifier.
        owner (str): Principal or squad responsible for this resource.
        tenant_urn (str | None): Tenant boundary for the operation.
        storage_key (str): Storage key.
        file_name (str): File name.
        content_type (str): Media type of the payload.
        size_bytes (int): Size bytes.
        sha256 (str | None): Sha256.
        replay_key_hash (str | None): Replay key hash.
        created_at (datetime): Time the record was created.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from models.document import Document
        >>> Document.__name__
        'Document'
    """

    __tablename__ = "document"

    id: int
    urn: UUID = UUIDField(unique=True)
    owner: str = StringField(min_length=1)
    tenant_urn: str | None = None
    storage_key: str = StringField(min_length=1, max_length=DBLimit.PATH, unique=True)
    file_name: str = StringField(min_length=1)
    content_type: str = StringField(min_length=1)
    size_bytes: int = IntegerField(gt=0)
    sha256: str | None = None
    replay_key_hash: str | None = None
    created_at: datetime

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "Document"
