## Context
Lattice serves PostgreSQL deployments and local file-based development. Its current middleware emits events to stderr.

## Goals / Non-Goals
Commit private reads before sending headers. Keep transaction writes off the request path and never capture bodies or credentials. No access dashboard or live migration.

## Decisions
Use the existing PostgreSQL pool and a local SQLite file. Correlate independent rows by transaction URN. A bounded worker batches summaries and drains before pool shutdown. Staff inserts use their own committed transaction. Keep sanitized request summaries on stderr.

## Risks / Trade-offs
Transaction logging is best effort during outages or overload. Staff audit failures block private reads. Both kinds of loss are counted and alerted on. Probes are excluded because fixed-interval traffic would dominate the table. Retention is a separate daily job with its own role so the runtime role stays insert-only. The backup dumps a fixed table list, so it requires the database history to equal the packaged migrations and restore confirms every listed table exists.
