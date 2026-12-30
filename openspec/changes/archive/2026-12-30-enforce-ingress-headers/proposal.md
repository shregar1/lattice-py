## Why
TLS terminates at the proxy. The loopback worker intentionally ignores forwarded protocol headers and cannot set HSTS for this deployment. A healthy response alone cannot confirm the HTTPS policy.

## What Changes
Set HSTS at the TLS boundary. Check the transport and cache policies on managed release probes.

## Capabilities
### Modified Capabilities
- `release-operations` validates authenticated readiness response headers.

## Impact
Proxy template, verification commands, regression tests and release instructions.
