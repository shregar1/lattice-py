## ADDED Requirements

### Requirement: Persist HTTP summaries
The application SHALL queue redacted summaries for database insertion without blocking HTTP responses and drain the queue during graceful shutdown.

#### Scenario: Completed or rejected request
- **WHEN** a request completes or is denied
- **THEN** its transaction URN, route template, method, status, duration and available identity are submitted to the log database

#### Scenario: Probe or metrics scrape
- **WHEN** a request targets `/health`, `/ready` or `/metrics`
- **THEN** it is written to stderr and no row is submitted

#### Scenario: Summary lost
- **WHEN** a summary is dropped by a full queue, a failed insert or a shutdown timeout
- **THEN** the `transaction_log_drops` counter increases by the number of summaries lost

### Requirement: Bounded transaction history
The release SHALL provide a scheduled job that deletes transaction summaries older than a configured number of days and leaves staff access rows unless asked.

#### Scenario: Daily retention
- **WHEN** the job runs with a 90 day period
- **THEN** only transaction summaries older than 90 days are deleted

### Requirement: Recoverable log tables
A snapshot SHALL contain every table its migration history records.

#### Scenario: Release older than the schema
- **WHEN** a release creates a snapshot of a database migrated by a newer release
- **THEN** creation fails before any file is marked complete

#### Scenario: Snapshot missing a recorded table
- **WHEN** a restored snapshot lacks a table its migration history records
- **THEN** restore fails before binding storage

### Requirement: Committed private reads
The application SHALL commit a staff access row before releasing marked private metadata.

#### Scenario: Audit storage fails
- **WHEN** the staff insert or commit fails
- **THEN** no private response is released and the `staff_access_log_failures` counter increases

#### Scenario: Local development
- **WHEN** no PostgreSQL URL is configured
- **THEN** the application persists both types of records locally in SQLite
