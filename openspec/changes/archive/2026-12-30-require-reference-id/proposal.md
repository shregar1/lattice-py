## Why

Client references must survive every layer so operators can correlate HTTP requests and service logs.

## What Changes

- **BREAKING** Require one validated X-Reference-ID for each HTTP API request.
- Propagate it through state, context, responses and logs. Identify service loggers by module.
- Bind optional Idempotency-Key and X-Device-Fingerprint and return both transaction and reference header pairs.
- Update clients and tests.

## Capabilities

### Modified Capabilities
- `runtime-lifecycle` requires client correlation on HTTP requests.

## Impact

API callers, probes, logging and request middleware change. Existing server transaction URNs remain separate.
