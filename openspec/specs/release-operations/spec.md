# release-operations Specification

## Purpose

Specifies tested operational requirements for release-operations.

## Requirements

### Requirement: Repeatable releases
The release workflow MUST validate production configuration and provide promotion, health checks and rollback.

#### Scenario: Repeatable releases
- **WHEN** release health fails
- **THEN** an operator can return to the previous artifact without deleting data

### Requirement: Operate and recover
Operators SHALL have diagnostics, upload reconciliation, backup and restoration procedures.

#### Scenario: Operate and recover
- **WHEN** an interrupted attempt leaves an orphan
- **THEN** operators can detect and resolve the mismatch using durable evidence

### Requirement: Isolate recovery targets
The system MUST bind a database to one storage destination and prevent restored reservations from authorizing cleanup.

#### Scenario: Backup overlaps a successful upload
- **WHEN** an upload commits after the snapshot and a restored database is paired with the source bucket
- **THEN** cleanup refuses to delete and the restored database has no source reservations

#### Scenario: Ambiguous recovery target
- **WHEN** the configured database endpoint cannot be resolved consistently
- **THEN** recovery stops before writing to either destination

### Requirement: Validate deployment identity
Releases MUST validate the stage and database target before migration, check stage before rollback and verify the tested artifact is serving.

#### Scenario: Different migration database
- **WHEN** runtime and migration credentials reference different targets
- **THEN** no migrations run

#### Scenario: Previous build responds
- **WHEN** a worker returns success with an unexpected release digest
- **THEN** activation fails

### Requirement: Detect missing checks
Monitoring MUST detect stale readiness checks and failed or overdue maintenance jobs.

#### Scenario: No recent readiness checks
- **WHEN** readiness stops completing while metrics remain available
- **THEN** the monitoring rules raise an alert

### Requirement: Protected release probes
Managed verification SHALL reject responses that omit the no-store cache directive or fail the configured HSTS policy on HTTPS.

#### Scenario: TLS terminates before the worker
- **WHEN** an HTTPS probe receives a correct identity but no transport policy
- **THEN** verification fails before staging writes

#### Scenario: Loopback probe
- **WHEN** an HTTP loopback probe receives the expected identity and no-store
- **THEN** verification permits the response without HSTS
