## Purpose

Specifies tested operational requirements for release-operations.

## ADDED Requirements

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
