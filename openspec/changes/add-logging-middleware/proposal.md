## Why
Separate HTTP transaction logging from context setup and record staff access to private document metadata.

## What Changes
Register transaction and staff access middleware. Mark document metadata as private and require an audit event before returning it.

## Capabilities
### New Capabilities
- `middleware-logging` covers HTTP transaction and staff audit events.
### Modified Capabilities
None.

## Impact
The application emits one request summary and, for successful private reads, a staff audit event to stderr. Operators control retention.
