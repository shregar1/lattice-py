## Decisions
Keep Pydantic and exception constructors in control of their fields. Resolve request context at log emission without interpreting model content as request metadata. Keep the verified tenant claim.

Use explicit package interfaces and an AST-based check of import blocks. Keep runtime IDs in DTOs and bind only URNs, verified role and masked client fields in shared logs. See docs/rules.md for the full layer responsibilities.
