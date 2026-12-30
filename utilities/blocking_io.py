"""Provide blocking io utilities operations.

Import run_blocking from utilities.blocking_io.

Class:
    None.

Method:
    run_blocking(operation, *args, **kwargs) (Any): Run blocking.

Var:
    None.

Example:
    >>> from utilities.blocking_io import run_blocking
    >>> from inspect import signature
    >>> 'operation' in signature(run_blocking).parameters
    True
"""

import asyncio
from collections.abc import Callable
from typing import Any


async def run_blocking(operation: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """Run blocking.

    Args:
        operation (Callable[..., Any]): Operation.
        args (Any): Additional positional arguments.
        kwargs (Any): Additional keyword arguments.

    Returns:
        Any: Run blocking result.

    Raises:
        None.
    """
    return await asyncio.to_thread(operation, *args, **kwargs)
