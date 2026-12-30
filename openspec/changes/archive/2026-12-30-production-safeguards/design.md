## Context
Deployment evidence must come from the target environment.
## Goals / Non-Goals
Protect sensitive identifiers and verify retry boundaries. Avoid public exposure during local tests.
## Decisions
Use process-specific keyed digests in logs and retain original values in request state only.
## Risks / Trade-offs
Correlation across restarts relies on transaction and reference identifiers.
