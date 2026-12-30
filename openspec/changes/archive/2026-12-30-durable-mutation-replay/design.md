## Context
Meridian scopes keys to authenticated callers and mutation targets.
## Goals / Non-Goals
Keep unkeyed calls compatible. Exclude authentication endpoints.
## Decisions
Store a scoped key digest with the immutable document metadata. Compare normalized input before replay.
Serialize competing writes and regenerate correlation fields per request.
## Risks / Trade-offs
After 24 hours clients must rely on normal resource constraints.
