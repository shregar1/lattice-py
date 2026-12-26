# Proposal

## Why

The backend starts with no business endpoints or runnable tests. Its reusable layers disagree about identity, upload contracts, transactions and downstream success.

## What Changes

- Ship a protected upload with a documented response, readiness and offline example.
- Run tests, strict simulation and installed-package checks in CI.
- **BREAKING** Require a transaction for row locks, reject malformed provider replies and distinguish queue errors from empty polls.
- Add migrations, shared client lifecycles, consistent dependency resolution and correct middleware order.

## Capabilities

### New Capabilities

- `document-upload` covers administrator uploads, limits and API contracts.
- `runtime-lifecycle` covers readiness, request policies, caching, persistence and diagnostics.
- `provider-contracts` covers integrations, MCP deployment and verification.

### Modified Capabilities

None.

## Impact

HTTP consumers need bearer credentials. Operators provision database migrations and storage for production. Existing provider integrations must handle explicit failures. Tests run without live cloud credentials.
