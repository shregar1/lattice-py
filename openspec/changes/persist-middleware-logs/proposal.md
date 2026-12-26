## Why
Staff reads need a committed audit record and operators need queryable HTTP summaries.

## What Changes
Persist transaction summaries and private read events. Add migration 0004, readiness checks, local storage and integration tests.

## Capabilities
### New Capabilities
- `middleware-logging` adds durable storage to the existing middleware.

### Modified Capabilities
None.

## Impact
Provision INSERT grants on the two log tables. Development uses SQLite when PostgreSQL is absent.
