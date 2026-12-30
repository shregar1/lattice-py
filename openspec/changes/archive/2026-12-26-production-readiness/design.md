# Design

## Context

The existing upload descriptor, document utilities and middleware already supply the public identifiers, limit and identity claims.

## Goals / Non-Goals

Make that endpoint testable and deployable. External identity issuance and cloud provisioning stay with the operator.

## Decisions

- Explicit router registration and FastAPI dependency graphs let handlers share request resources and allow async overrides. Retain synchronous factories for scripts.
- Production uses private object storage and PostgreSQL metadata. A random storage key per attempt allows cleanup without overwriting another request. An offline app uses temporary resources.
- A single operation descriptor drives authorization, size and response validation. Readiness reflects required dependencies. Optional clients are imported on demand where practical.
- Test provider responses with fakes and transactions with a disposable database. Use a shared atomic store for multi-worker MCP.

## Risks / Trade-offs

Storage and SQL cannot commit atomically. Compensate failed writes and monitor cleanup failures. Worker-local fallback state is ephemeral. Shared state is needed for cross-worker limits and codes.

## Migration Plan

Apply versioned migrations before routing traffic, configure secrets and storage, and verify readiness. Roll back the application independently and keep additive schema and documents intact.
