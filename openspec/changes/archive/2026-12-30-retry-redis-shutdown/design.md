## Decision
Use the public asynchronous close operation a second time only for a Redis close timeout. The locked Redis client initiates socket close before waiting and can time out while waiting under load. Its pool can be closed again to release remaining connections. Log the retry without connection details. Keep the existing exit stack and preserve ownership of injected clients.

## Limits
A second close is idempotent and cannot confirm a remote TCP acknowledgement. Persistent errors and cancellation must still surface. Never replay a Redis command or upload.
