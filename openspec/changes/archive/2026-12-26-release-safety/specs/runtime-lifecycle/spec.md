## Purpose

Specifies tested operational requirements for runtime-lifecycle.

## ADDED Requirements

### Requirement: Writable dependencies
The service SHALL verify database write permission and bound storage probes.

#### Scenario: Writable dependencies
- **WHEN** the runtime role only has read access
- **THEN** readiness fails while liveness succeeds

### Requirement: Mounted deployments
The service SHALL apply the same route policies under an ASGI prefix and at root.

#### Scenario: Mounted deployments
- **WHEN** an operation is mounted under a prefix
- **THEN** its probe exemptions, permissions and size limits remain consistent

### Requirement: Shared quotas
The limiter SHALL charge only accepted quota checks across all applicable buckets.

#### Scenario: Shared quotas
- **WHEN** a user has exhausted their budget
- **THEN** rejecting the request does not consume another bucket
