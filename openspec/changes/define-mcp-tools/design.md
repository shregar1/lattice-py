## Context
The catalog derives tools from API metadata.
## Goals / Non-Goals
Separate tool definitions from SDK rendering. Preserve call routing.
## Decisions
Build one definition per visible operation after access filtering. Derive schemas from request models to avoid duplicate declarations.
## Risks / Trade-offs
Metadata drift could change client behavior. Compare tool schemas, names and hints.
