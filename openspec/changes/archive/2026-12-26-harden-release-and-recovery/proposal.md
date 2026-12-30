# Proposal

## Why

Recovery can retain stale cleanup authority over source data. Deployment can accept a different database, bucket, quota policy or running build than the operator intended.

## What Changes

- **BREAKING** Require explicit database and bucket pairing, deploy stage and production settings. Prevent source reservations from entering recovery.
- Record document digests, enforce admission before parsing, and bound scanner and policy refresh work.
- Test the actual quota operations and release artifact, verify running identity, and alert on stalled probes and timer failures.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-operations` covers safe targets, release verification, restore and monitoring.
- `document-upload` covers early admission and file integrity.
- `runtime-lifecycle` covers timeouts and verified quota operations.

## Impact

One additive PostgreSQL migration, operator setup, CI, runtime policy, backups and regression tests. Existing metadata and the public upload response remain compatible.
