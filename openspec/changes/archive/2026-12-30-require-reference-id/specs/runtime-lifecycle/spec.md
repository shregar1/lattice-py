## ADDED Requirements

### Requirement: Client reference ID
Every HTTP API request SHALL carry exactly one valid X-Reference-ID. Service logs SHALL identify their module and include the client reference and server transaction URN.

#### Scenario: Missing or invalid client reference
- **WHEN** the ID is missing, repeated, empty or malformed
- **THEN** middleware returns HTTP 400 before executing the operation

#### Scenario: Accepted client reference
- **WHEN** the ID is valid
- **THEN** request state, downstream layers, logs and response headers share the client reference while the server generates its own transaction URN

#### Scenario: Correlation metadata
- **WHEN** a client supplies Idempotency-Key or X-Device-Fingerprint
- **THEN** each supplied value reaches request state and logs and X-Idempotency-Key is ignored

#### Scenario: Response headers
- **WHEN** a request succeeds or fails
- **THEN** X-Transaction-ID and X-Transaction-URN carry the server transaction ID and X-Reference-ID and X-Reference-URN carry the validated reference or an empty value
