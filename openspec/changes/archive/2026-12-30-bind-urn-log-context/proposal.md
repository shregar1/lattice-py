## Why
Operators need consistent URNs across logs without duplicate or internal IDs.

## What Changes
Bind the verified role and existing tenant claim, remove ID bindings and keep HTTP identifiers unchanged.

## Capabilities
### Modified Capabilities
- runtime-lifecycle

## Impact
Log consumers should use urn, reference_urn, user_urn and tenant_urn.
