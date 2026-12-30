## Why
A lost response can cause a client to repeat an expensive document upload.

## What Changes
Replay successful keyed results for 24 hours and reject conflicting retries.

## Capabilities
### Modified Capabilities
- `document-upload` adds retry protection for document upload.

## Impact
The API advertises replay through Idempotency-Replayed and persists retry information.
