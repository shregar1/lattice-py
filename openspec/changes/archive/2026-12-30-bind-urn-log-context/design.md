## Context
Lattice authenticates distinct subjects and tenants.

## Decisions
Use verified JWT claims for the role and tenant. Keep IDs internal to request state and DTOs. Check structured Loguru records including the transaction completion event.

## Risks
A missing tenant stays unset and renders as a dash.
