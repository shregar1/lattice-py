# Spec Delta

## Purpose

Allows an authenticated administrator to store a document through the documented HTTP interface.

## ADDED Requirements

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
