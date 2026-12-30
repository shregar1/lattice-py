## ADDED Requirements

### Requirement: Bound optional dependencies
Scanning and configured policy reads SHALL complete or fail within bounded time and policy refresh intervals SHALL allow healthy reads to stay fresh.

#### Scenario: Scanner stalls
- **WHEN** the scanner stalls during writes and socket teardown
- **THEN** the request fails without publication and releases capacity

### Requirement: Test operational quotas
Every supported production entry point MUST enforce release policy and preflight MUST demonstrate shared quota enforcement.

#### Scenario: Limited Redis permissions
- **WHEN** the quota service can run a constant script but cannot charge a budget
- **THEN** preflight fails even if worker-local limits are available
