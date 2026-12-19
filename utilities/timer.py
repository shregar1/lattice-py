import functools
import inspect
import time
from collections.abc import Callable
from typing import Any

from startup import logger


def timer(label: str | None = None) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        name = label or fn.__qualname__

        def log(started_at: float) -> None:
            logger.info("{} took {:.2f} ms", name, (time.perf_counter() - started_at) * 1000)

        if inspect.iscoroutinefunction(fn):

            @functools.wraps(fn)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                started_at = time.perf_counter()
                try:
                    return await fn(*args, **kwargs)
                finally:
                    log(started_at)

            return async_wrapper

        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            started_at = time.perf_counter()
            try:
                return fn(*args, **kwargs)
            finally:
                log(started_at)

        return wrapper

    return decorator
