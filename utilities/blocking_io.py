import asyncio
from collections.abc import Callable
from typing import Any


async def run_blocking(operation: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    return await asyncio.to_thread(operation, *args, **kwargs)
