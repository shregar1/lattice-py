## ADDED Requirements

### Requirement: Signed HTTP device context
The request middleware SHALL verify exactly one X-Device-Fingerprint and retain matching request and reference identifiers before and after authentication.

#### Scenario: Untrusted device
- **WHEN** a fingerprint is missing, duplicated, malformed or incorrectly signed
- **THEN** return HTTP 400 before dispatch without logging the supplied value

#### Scenario: Authenticated device
- **WHEN** a verified request authenticates without an idempotency key
- **THEN** post-validation context carries the verified identity and preserves the original correlation fields
