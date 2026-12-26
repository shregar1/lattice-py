## ADDED Requirements

### Requirement: Verify stored contents
New uploads SHALL persist an original content digest and backup and audit SHALL detect discrepancies.

#### Scenario: Same size replacement
- **WHEN** a stored document is replaced with different bytes of equal length
- **THEN** audit reports an error and backup creation fails

### Requirement: Authorize before parsing
The server MUST refuse disallowed upload roles before processing a multipart body or consuming upload capacity.

#### Scenario: Authenticated non-admin
- **WHEN** a non-admin submits a valid upload request
- **THEN** the server responds with 403 without reading the body
