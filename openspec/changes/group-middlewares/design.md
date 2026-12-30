## Context
Lattice shares ten layers with Meridian and also limits concurrent uploads.

## Goals / Non-Goals
Align common package paths and preserve behavior. Lattice has no logging middleware to move.

## Decisions
Keep upload concurrency with request payload size because both constrain incoming bodies. Use sibling access and response packages.

## Risks / Trade-offs
Direct imports and string-based test patches need the new paths. Search for stale references and run tests.
