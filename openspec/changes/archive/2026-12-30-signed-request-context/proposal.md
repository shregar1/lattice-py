## Why
A syntactically valid string is insufficient evidence of device issuance.
## What Changes
- **BREAKING** Require a signed X-Device-Fingerprint on HTTP requests.
- Construct immutable pre-authentication and post-authentication request context DTOs.
## Capabilities
### Modified Capabilities
- `runtime-lifecycle` verifies issued fingerprints.
## Impact
HTTP clients and probes must present a provisioned proof. Idempotency-Key stays optional.
