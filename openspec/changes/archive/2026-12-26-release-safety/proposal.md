## Why

A lost acknowledgement can cause document loss. Readiness passes for a database that cannot persist uploads. Operators need a repeatable release and recovery procedure.

## What Changes

- Make cleanup depend on proven failure, detect incomplete uploads and validate write capabilities.
- Bound dependencies and upload concurrency. Normalize mounted routes and handle shared limits consistently.
- Add release checks, operational telemetry, backup and recovery tooling, scanning support, rotation and provider contract tests.

## Capabilities

### New Capabilities

- `release-operations` covers deployment gates, diagnostics, recovery and release verification.

### Modified Capabilities

- `document-upload` adds durability and admission requirements.
- `runtime-lifecycle` adds writable readiness, policy and capacity requirements.
- `provider-contracts` adds explicit correlation and integration constraints.

## Impact

Production requires migration and operational configuration. Optional integrations need validated credentials and sandbox verification. Existing documents must survive upgrades.
