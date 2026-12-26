from contextvars import ContextVar
from typing import Any

_CURRENT: ContextVar[dict[str, Any] | None] = ContextVar("request_context", default=None)


def set_request_context(**values: Any) -> None:
    _CURRENT.set({**(_CURRENT.get() or {}), **values})


def get_request_context(key: str, default: Any = None) -> Any:
    return (_CURRENT.get() or {}).get(key, default)


def clear_request_context() -> None:
    _CURRENT.set(None)
