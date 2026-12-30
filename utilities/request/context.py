"""Provide context request utilities operations.

Import set_request_context, get_request_context, clear_request_context from utilities.request.context.

Class:
    None.

Method:
    set_request_context(**values) (None): Set request context.
    get_request_context(key, default=None) (Any): Get request context.
    clear_request_context() (None): Clear request context.

Var:
    None.

Example:
    >>> from utilities.request.context import set_request_context
    >>> from inspect import signature
    >>> 'values' in signature(set_request_context).parameters
    True
"""

from contextvars import ContextVar
from typing import Any

_CURRENT: ContextVar[dict[str, Any] | None] = ContextVar("request_context", default=None)


def set_request_context(**values: Any) -> None:
    """Set request context.

    Args:
        values (Any): Values.

    Returns:
        None.

    Raises:
        None.
    """
    _CURRENT.set({**(_CURRENT.get() or {}), **values})


def get_request_context(key: str, default: Any = None) -> Any:
    """Get request context.

    Args:
        key (str): Lookup key for the requested entry.
        default (Any): Fallback when no explicit value is supplied.

    Returns:
        Any: Request context returned to the caller.

    Raises:
        None.
    """
    return (_CURRENT.get() or {}).get(key, default)


def clear_request_context() -> None:
    """Clear request context.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    _CURRENT.set(None)
