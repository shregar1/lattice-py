## Context

PostgreSQL and object storage cannot share a commit. The deployment environment and real provider credentials are external to the checkout.

## Goals / Non-Goals

Prevent deletion on ambiguous completion. Keep readiness cheap, bounded and useful. Deliver a repeatable promotion and rollback workflow. No live deployment or change to cloud accounts is part of this implementation.

## Decisions

- Preserve uncertain writes and reconcile from persistent evidence. Isolate storage operations from unrelated objects.
- Use a shared route-relative policy, explicit budgets, and health signals. Keep administration and monitoring separate from public traffic.
- Keep the admin upload private. Provide opt-in integrations with independent tests.
- Exercise real disposable PostgreSQL and Redis and deterministic provider doubles. Supply deployment smoke tests for external infrastructure.

## Risks / Trade-offs

Recovery might defer deletion to favor preservation. Worker fallback is local. Deployments must validate recovery, load and provider permissions. Operators supply trusted secrets and targets.

## Migration Plan

Run additive migrations, prepare deployment configuration, exercise isolated recovery, promote the verified artifact, and preserve data on rollback.
