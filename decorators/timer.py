import inspect
import time
from collections.abc import Callable
from functools import wraps
from typing import Any

from decorators.abstraction import IDecorator


class TimerDecorator(IDecorator):
    def decorate(self, label: str | None = None) -> Callable:
        def decorator(func: Callable) -> Callable:
            name = label or func.__qualname__

            if inspect.iscoroutinefunction(func):

                @wraps(func)
                async def async_wrapped(*args: Any, **kwargs: Any) -> Any:
                    started_at = time.perf_counter()
                    try:
                        return await func(*args, **kwargs)
                    finally:
                        self._log(name, started_at)

                return async_wrapped

            @wraps(func)
            def wrapped(*args: Any, **kwargs: Any) -> Any:
                started_at = time.perf_counter()
                try:
                    return func(*args, **kwargs)
                finally:
                    self._log(name, started_at)

            return wrapped

        return decorator

    def _log(self, name: str, started_at: float) -> None:
        self.logger.info("{} took {:.2f} ms", name, (time.perf_counter() - started_at) * 1000)

    @property
    def entity(self) -> str:
        return "TimerDecorator"


timer = TimerDecorator().decorate
