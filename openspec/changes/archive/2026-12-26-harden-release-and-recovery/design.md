# Design

## Context

A transaction protects an active upload reservation, but a snapshot may see its committed precursor. A separate operator starts migration, recovery and reconciliation processes using different credentials.

## Goals / Non-Goals

Protect data across process and deployment boundaries. Preserve compatibility with existing metadata, local development and single-host deployment. Rollout to live infrastructure and selection of business recovery objectives remain operator decisions.

## Decisions

- Establish one immutable database name, endpoint and bucket pairing with an explicit provisioning operation. Operations read this mapping. Restores exclude transient authority and establish a fresh pairing after verification.
- Add a nullable SHA-256 column for existing rows. Store new digests before metadata commit and stream checks when auditing.
- Resolve explicit PostgreSQL endpoints consistently, compare migration and runtime targets and require stage on rollback. Promote and verify a single artifact by digest.
- Reuse the Redis limiter script in preflight. Keep fallback for runtime outages. Bound external waits and export alert signals for completed checks and jobs.

## Risks / Trade-offs

Content verification requires object read bandwidth. Schedule audits for the dataset size. The first upgrade requires provisioning before serving. Prior code can read the additive schema, but must never operate the new recovery procedure.
