from contextvars import ContextVar
from typing import Any

_CURRENT: ContextVar[dict[str, Any]] = ContextVar("request_context", default={})


def set_request_context(**values: Any) -> None:
    _CURRENT.set({**_CURRENT.get(), **values})


def get_request_context(key: str, default: Any = None) -> Any:
    return _CURRENT.get().get(key, default)


def clear_request_context() -> None:
    _CURRENT.set({})
