## Context
Lattice already supports constructor Depends and keyed factories. Preserve that graph, including asynchronous FastAPI overrides.

## Decisions
Centralize middleware composition. Reuse per-application clients. Resolve model classes, repositories and services through their existing registries. Inject DTO types without sharing payloads. Translate application failures at HTTP boundaries. Scope request overrides and clear them on exit.

## Risks
Order changes can affect security and streaming. Test rejection, audit failure, resource shutdown, provider substitution and schema equality using local services.
