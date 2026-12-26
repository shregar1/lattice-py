## Purpose

Specifies tested operational requirements for provider-contracts.

## ADDED Requirements

### Requirement: Correlate results
Clients SHALL reject mismatched payment references and failed LLM responses.

#### Scenario: Correlate results
- **WHEN** a provider returns failure inside a transport success
- **THEN** the result is rejected or fallback supplies a valid response

### Requirement: Consistent cache fallback
Cache fallback MUST discard stale state after recovery.

#### Scenario: Consistent cache fallback
- **WHEN** a successful remote write follows a local fallback write
- **THEN** a later outage cannot resurrect the older value
