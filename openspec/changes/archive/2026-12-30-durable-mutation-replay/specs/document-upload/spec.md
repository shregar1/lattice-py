## ADDED Requirements

### Requirement: Durable document upload replay
The server SHALL replay successful document upload results for 24 hours for the same authenticated scope, target, Idempotency-Key and payload, preserving fresh request correlation.

#### Scenario: Retry after success
- **WHEN** a matching request arrives within the replay window
- **THEN** the server returns the original result with Idempotency-Replayed set to true without repeating the write

#### Scenario: Conflict
- **WHEN** the key is in progress or the payload differs within the window
- **THEN** the server returns HTTP 409

#### Scenario: Failed attempt
- **WHEN** a write failed before commit
- **THEN** a retry may attempt the operation again
