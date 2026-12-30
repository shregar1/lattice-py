## Context
The two repositories share Python documentation rules.
## Decisions
Inventory Python sources from Git. Check docstrings using Python syntax trees, preserving existing explanations, examples and implementation behavior.
## Risks
FastAPI and argparse consume docstrings. Compare generated schemas and preserve concise help.

## Validation
The four Pydantic schemas share a parser that preserves section order and checks structured entries. The checker reads source with ast and resolves the schema classes through the local DTO provider. Standalone examples use the same public imports as callers. Command help uses the first line. OpenAPI generation omits internal docstring inventories.
