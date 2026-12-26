## Purpose

Specifies tested operational requirements for document-upload.

## ADDED Requirements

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
