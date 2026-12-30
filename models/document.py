from datetime import datetime
from uuid import UUID

from constants.db.limit import DBLimit
from models.abstraction import IModel
from models.fields import IntegerField, StringField, UUIDField


class Document(IModel):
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
        return "Document"
