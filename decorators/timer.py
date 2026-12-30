"""Define timer decorator behavior for IDecorator.

Import TimerDecorator, timer from decorators.timer.

Class:
    TimerDecorator: Define timer decorator behavior for IDecorator.

Method:
    None.

Var:
    timer (Any): Timer.

Example:
    >>> from decorators.timer import TimerDecorator
    >>> from inspect import signature
    >>> 'label' in signature(TimerDecorator.decorate).parameters
    True
"""

import inspect
import time
from collections.abc import Callable
from functools import wraps
from typing import Any

from decorators.abstraction import IDecorator


class TimerDecorator(IDecorator):
    """Define timer decorator behavior for IDecorator.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        decorate(label=None) (Callable): Record elapsed time around the decorated operation.

    Example:
        >>> from decorators.timer import TimerDecorator
        >>> from inspect import signature
        >>> 'label' in signature(TimerDecorator.decorate).parameters
        True
    """

    def decorate(self, label: str | None = None) -> Callable:
        """Record elapsed time around the decorated operation.

        Args:
            label (str | None): Display label.

        Returns:
            Callable: Decorator returned to the caller.

        Raises:
            None.
        """

        def decorator(func: Callable) -> Callable:
            """Record elapsed time around the decorated operation.

            Args:
                func (Callable): Func.

            Returns:
                Callable: Decorator result.

            Raises:
                None.
            """
            name = label or func.__qualname__

            if inspect.iscoroutinefunction(func):

                @wraps(func)
                async def async_wrapped(*args: Any, **kwargs: Any) -> Any:
                    """Return async wrapped.

                    Args:
                        args (Any): Additional positional arguments.
                        kwargs (Any): Additional keyword arguments.

                    Returns:
                        Any: Async wrapped result.

                    Raises:
                        None.
                    """
                    started_at = time.perf_counter()
                    try:
                        return await func(*args, **kwargs)
                    finally:
                        self._log(name, started_at)

                return async_wrapped

            @wraps(func)
            def wrapped(*args: Any, **kwargs: Any) -> Any:
                """Record elapsed time around the decorated operation.

                Args:
                    args (Any): Additional positional arguments.
                    kwargs (Any): Additional keyword arguments.

                Returns:
                    Any: Wrapped result.

                Raises:
                    None.
                """
                started_at = time.perf_counter()
                try:
                    return func(*args, **kwargs)
                finally:
                    self._log(name, started_at)

            return wrapped

        return decorator

    def _log(self, name: str, started_at: float) -> None:
        """Log timer decorator.

        Args:
            name (str): Name that identifies the requested item.
            started_at (float): Time the record was started.

        Returns:
            None.

        Raises:
            None.
        """
        self.logger.info(f"{name} took {(time.perf_counter() - started_at) * 1000:.2f} ms")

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
        return "TimerDecorator"


timer = TimerDecorator().decorate
