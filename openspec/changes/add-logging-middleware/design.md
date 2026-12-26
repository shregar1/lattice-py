## Context
Lattice uses ASGI, Loguru and optional document reads. It has no Meridian logging repositories.

## Goals / Non-Goals
Preserve correlation headers, streaming and HTTP status reporting. Avoid recording payloads or credentials. Database retention is outside this change.

## Decisions
Observe ASGI response headers without buffering. Run transaction logging inside request context and outside authentication. Match staff reads by registered operation ID and log the validated document UUID before sending headers. Propagate audit sink failures to the exception handler.

## Risks / Trade-offs
The audit stream contains identifiers. Restrict access to collected logs. A sink failure prevents a private read.
