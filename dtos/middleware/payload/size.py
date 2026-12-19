from typing import Annotated, Self

from pydantic import ConfigDict, Field, model_validator

from dtos.middleware.abstraction import IMiddlewareDTO

Limit = Annotated[int | None, Field(default=None, ge=0, strict=True)]


class PayloadSizeDTO(IMiddlewareDTO):
    # A limit left out is not set. In a rule for one API, that keeps the global limit.
    model_config = ConfigDict(extra="forbid", frozen=True)

    # JSON, text and URL-encoded bodies.
    min_body_bytes: Limit
    max_body_bytes: Limit
    # Each file, whether it is part of a form or sent as the whole body.
    min_file_bytes: Limit
    max_file_bytes: Limit
    # Files in one multipart form.
    min_files: Limit
    max_files: Limit
    # A whole multipart form, with every file and field.
    min_upload_bytes: Limit
    max_upload_bytes: Limit
    # Each text field in a multipart form.
    max_field_bytes: Limit
    max_header_bytes: Limit
    max_url_bytes: Limit

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        for name in ("body_bytes", "file_bytes", "files", "upload_bytes"):
            minimum, maximum = getattr(self, f"min_{name}"), getattr(self, f"max_{name}")
            if minimum is not None and maximum is not None and minimum > maximum:
                raise ValueError(f"min_{name} cannot be more than max_{name}")
        return self

    def merge(self, other: "PayloadSizeDTO") -> "PayloadSizeDTO":
        return PayloadSizeDTO(**{**self.model_dump(exclude_none=True), **other.model_dump(exclude_none=True)})

    @property
    def entity(self) -> str:
        return "PayloadSizeDTO"
