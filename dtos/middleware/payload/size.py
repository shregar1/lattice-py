"""Represent payload size data exchanged between layers.

Import PayloadSizeDTO, Limit from dtos.middleware.payload.size.

Class:
    PayloadSizeDTO: Represent payload size data exchanged between layers.

Method:
    None.

Var:
    Limit (Any): Limit.

Example:
    >>> from dtos.middleware.payload.size import PayloadSizeDTO
    >>> callable(PayloadSizeDTO.check_ranges)
    True
"""

from typing import Annotated, Self

from pydantic import ConfigDict, Field, model_validator

from dtos.middleware.payload.abstraction import IPayloadMiddlewareDTO
from utilities.pydantic import CountField

Limit = Annotated[int | None, Field(ge=0, strict=True)]


class PayloadSizeDTO(IPayloadMiddlewareDTO):
    """Represent payload size data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        min_body_bytes (Limit): Smallest JSON, text or URL-encoded body, in bytes.
        max_body_bytes (Limit): Largest JSON, text or URL-encoded body, in bytes.
        min_file_bytes (Limit): Smallest file, in a form or sent as the whole body, in bytes.
        max_file_bytes (Limit): Largest file, in a form or sent as the whole body, in bytes.
        min_files (Limit): Fewest files in one multipart form.
        max_files (Limit): Most files in one multipart form.
        min_upload_bytes (Limit): Smallest multipart form, with every file and field, in bytes.
        max_upload_bytes (Limit): Largest multipart form, with every file and field, in bytes.
        max_field_bytes (Limit): Largest text field in a multipart form, in bytes.
        max_header_bytes (Limit): Largest headers, in bytes.
        max_url_bytes (Limit): Longest address, in bytes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        check_ranges() (Self): Check ranges.
        merge(other) ('PayloadSizeDTO'): Return merge for PayloadSizeDTO.

    Example:
        >>> from dtos.middleware.payload.size import PayloadSizeDTO
        >>> callable(PayloadSizeDTO.check_ranges)
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={
            "description": "Size limits for a request. One left out is not set. In a rule for one API, that keeps the global limit."
        },
    )

    min_body_bytes: Limit = CountField.output(
        default=None, description="Smallest JSON, text or URL-encoded body, in bytes"
    )
    max_body_bytes: Limit = CountField.output(
        default=None, description="Largest JSON, text or URL-encoded body, in bytes"
    )
    min_file_bytes: Limit = CountField.output(
        default=None, description="Smallest file, in a form or sent as the whole body, in bytes"
    )
    max_file_bytes: Limit = CountField.output(
        default=None, description="Largest file, in a form or sent as the whole body, in bytes"
    )
    min_files: Limit = CountField.output(default=None, description="Fewest files in one multipart form")
    max_files: Limit = CountField.output(default=None, description="Most files in one multipart form")
    min_upload_bytes: Limit = CountField.output(
        default=None, description="Smallest multipart form, with every file and field, in bytes"
    )
    max_upload_bytes: Limit = CountField.output(
        default=None, description="Largest multipart form, with every file and field, in bytes"
    )
    max_field_bytes: Limit = CountField.output(
        default=None, description="Largest text field in a multipart form, in bytes"
    )
    max_header_bytes: Limit = CountField.output(default=None, description="Largest headers, in bytes")
    max_url_bytes: Limit = CountField.output(default=None, description="Longest address, in bytes")

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        """Check ranges.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            ValueError: Min_name cannot be more than max_name.
        """
        for name in ("body_bytes", "file_bytes", "files", "upload_bytes"):
            minimum, maximum = getattr(self, f"min_{name}"), getattr(self, f"max_{name}")
            if minimum is not None and maximum is not None and minimum > maximum:
                raise ValueError(f"min_{name} cannot be more than max_{name}")
        return self

    def merge(self, other: "PayloadSizeDTO") -> "PayloadSizeDTO":
        """Return merge for PayloadSizeDTO.

        Args:
            other ('PayloadSizeDTO'): Other.

        Returns:
            'PayloadSizeDTO': Merge result for PayloadSizeDTO.

        Raises:
            None.
        """
        return PayloadSizeDTO(**{**self.model_dump(exclude_none=True), **other.model_dump(exclude_none=True)})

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
        return "PayloadSizeDTO"
