## ADDED Requirements

### Requirement: HTTP transaction records
Each HTTP request SHALL produce one summary including method, route template, status, elapsed time and transaction URN without raw URLs, credentials or payloads.

#### Scenario: Request rejected or fails
- **WHEN** a request is rejected or raises an exception
- **THEN** the transaction event records the resulting status with its correlation identifier

### Requirement: Staff access records
Successful administrator reads of marked private data SHALL be logged before release with user, tenant, IP, operation, data kind, document identifier and transaction identifier.

#### Scenario: Private read
- **WHEN** a staff member successfully reads document metadata
- **THEN** the server emits a staff event before sending the response and withholds the data on audit failure

#### Scenario: Unsuccessful or unrelated request
- **WHEN** a read is denied or a request targets an unmarked API
- **THEN** no staff access event is emitted
