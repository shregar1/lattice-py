"""Describe the fields carried by PostRequestContext.

Import PostRequestContext from dtos.middleware.request_context.post.

Class:
    PostRequestContext: Describe the fields carried by PostRequestContext.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.request_context.post import PostRequestContext
    >>> from inspect import signature
    >>> 'value' in signature(PostRequestContext.valid_identity).parameters
    True
"""

from typing import Self

from pydantic import field_validator

from dtos.middleware.request_context.pre import PreRequestContext


class PostRequestContext(PreRequestContext):
    # Service tokens and external subjects may have no local numeric IDs.
    """Describe the fields carried by PostRequestContext.

    Attributes:
        user_id (int | str | None): Internal account identifier.
        user_urn (str | None): Stable identifier of the authenticated user.
        user_type_id (int | str | None): Foreign key identifying the account type.
        user_type_code (str | None): Role code of the authenticated account.
        tenant_urn (str | None): Tenant boundary for the operation.

    Methods:
        valid_identity(value) (Any): Validate the authenticated identity fields as a unit.
        authenticated(pre, **identity) (Self): Return authenticated for PostRequestContext.

    Example:
        >>> from dtos.middleware.request_context.post import PostRequestContext
        >>> from inspect import signature
        >>> 'value' in signature(PostRequestContext.valid_identity).parameters
        True
    """

    user_id: int | str | None
    user_urn: str | None
    user_type_id: int | str | None
    user_type_code: str | None = None
    tenant_urn: str | None = None

    @field_validator("user_id", "user_urn", "user_type_id", "user_type_code", "tenant_urn")
    @classmethod
    def valid_identity(cls, value):
        """Validate the authenticated identity fields as a unit.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            ValueError: Invalid identity field.
        """
        if isinstance(value, str) and (not value.strip() or not value.isprintable() or len(value) > 255):
            raise ValueError("Invalid identity field")
        return value

    @classmethod
    def authenticated(cls, pre: PreRequestContext, **identity) -> Self:
        """Return authenticated for PostRequestContext.

        Args:
            pre (PreRequestContext): Pre.
            identity (dict): Principal associated with this request.

        Returns:
            Self: Authenticated result for PostRequestContext.

        Raises:
            None.
        """
        return cls(**pre.model_dump(), **identity)
