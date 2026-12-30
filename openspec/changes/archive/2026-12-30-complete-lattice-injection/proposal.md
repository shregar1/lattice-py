## Why
Direct constructors bypass provider overrides and duplicate middleware wiring.

## What Changes
Adopt the shared factory rules for the Lattice API, middleware, service graph, DTOs, exceptions, utilities and persistence adapters.

## Capabilities
### Modified Capabilities
- `runtime-lifecycle` covers dependency injection, scope and cleanup.

## Impact
Preserve HTTP and MCP contracts, opt-in routes, storage ownership, security order and test overrides.
