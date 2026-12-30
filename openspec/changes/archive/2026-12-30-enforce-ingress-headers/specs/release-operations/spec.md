## ADDED Requirements

### Requirement: Protected release probes
Managed verification SHALL reject responses that omit the no-store cache directive or fail the configured HSTS policy on HTTPS.

#### Scenario: TLS terminates before the worker
- **WHEN** an HTTPS probe receives a correct identity but no transport policy
- **THEN** verification fails before staging writes

#### Scenario: Loopback probe
- **WHEN** an HTTP loopback probe receives the expected identity and no-store
- **THEN** verification permits the response without HSTS
