from typing import Self

from pydantic import field_validator

from dtos.middleware.request_context.pre import PreRequestContext


class PostRequestContext(PreRequestContext):
    # Service tokens and external subjects may have no local numeric IDs.
    user_id: int | str | None
    user_urn: str | None
    user_type_id: int | str | None
    user_type_code: str | None = None
    tenant_urn: str | None = None

    @field_validator("user_id", "user_urn", "user_type_id", "user_type_code", "tenant_urn")
    @classmethod
    def valid_identity(cls, value):
        if isinstance(value, str) and (not value.strip() or not value.isprintable() or len(value) > 255):
            raise ValueError("Invalid identity field")
        return value

    @classmethod
    def authenticated(cls, pre: PreRequestContext, **identity) -> Self:
        return cls(**pre.model_dump(), **identity)
