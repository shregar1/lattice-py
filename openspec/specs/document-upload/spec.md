# document-upload Specification

## Purpose

Allows an authenticated administrator to store a document through the documented HTTP interface.

## Requirements

### Requirement: Upload one document
The API SHALL validate and persist one supported multipart file of at most 25 MiB and return a typed 201 envelope.

#### Scenario: Valid upload
- **WHEN** an authorized administrator submits a valid file with a UUID
- **THEN** one object is stored and the response contains its identifier, type, name, size and creation time

#### Scenario: Invalid file
- **WHEN** a file exceeds 25 MiB or has invalid content
- **THEN** the request fails with a structured 4xx response and saves nothing

### Requirement: Restrict uploads
The API MUST authenticate callers and enforce the operation's user types before storage.

#### Scenario: Missing credentials
- **WHEN** an unauthenticated caller requests upload
- **THEN** the response is 401 and no storage call is made

#### Scenario: Forbidden caller
- **WHEN** a caller lacks the admin role or belongs to a blocked tenant
- **THEN** the response is 403 and no storage call is made

### Requirement: Preserve committed documents
The service MUST keep the object when the result of a metadata commit is unknown.

#### Scenario: Preserve committed documents
- **WHEN** an upload loses acknowledgement or encounters repeated cancellation
- **THEN** the object survives until the durable outcome can be established

### Requirement: Limit upload work
The service SHALL bound concurrent uploads and support configured content scanning.

#### Scenario: Limit upload work
- **WHEN** the admission budget is exhausted or a required scanner cannot verify a file
- **THEN** the upload fails before storage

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
