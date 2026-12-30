## Context

Previously the middleware generated a fallback when callers omitted their reference.

## Goals / Non-Goals

Preserve a separate server transaction URN and existing referenceUrn responses. Keep request data isolated across tasks.

## Decisions

Require one X-Reference-ID of 1–128 ASCII letters, digits, dots, colons, underscores or hyphens. Reject bad input before authentication, never log invalid values and bind validated references through the inherited layer logger.

## Risks / Trade-offs

Existing clients must supply the new header, including monitoring and test clients. Verify failures with a raw client.
