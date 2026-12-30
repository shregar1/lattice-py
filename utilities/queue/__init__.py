"""Expose the public interface of utilities.queue.

Import shared names from utilities.queue and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.queue.
    sqs.py: Define sqs queue utilities types.

Example:
    >>> from utilities.queue import QueueConfigurationError
    >>> QueueConfigurationError is not None
    True
"""

from utilities.queue.abstraction import IQueueUtility
from utilities.queue.sqs import QueueConfigurationError, QueueError, SQSUtility, SendReceipt

__all__ = [
    "IQueueUtility",
    "QueueConfigurationError",
    "QueueError",
    "SQSUtility",
    "SendReceipt",
]
