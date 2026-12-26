# provider-contracts Specification

## Purpose

Defines observable provider results and release checks for consumers of the backend package.

## Requirements

### Requirement: Validated results
Provider clients MUST distinguish invalid results from success.

#### Scenario: Invalid provider response
- **WHEN** payment order details disagree, a generated response violates its schema or an MCP result has an unsupported shape
- **THEN** the invalid response is rejected or a configured fallback supplies a valid result

#### Scenario: Queue outage
- **WHEN** a queue poll fails
- **THEN** clients can distinguish the error from an empty queue

### Requirement: Portable server
The installed package SHALL provide MCP sign-in resources and support single-use authorization codes across configured workers.

#### Scenario: Shared store
- **WHEN** two workers exchange the same code through a shared store
- **THEN** at most one exchange succeeds

### Requirement: Executable verification
Strict simulation SHALL fail when coverage is missing.

#### Scenario: Missing journeys
- **WHEN** no cases are executed or an API has no sample
- **THEN** strict simulation exits unsuccessfully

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
