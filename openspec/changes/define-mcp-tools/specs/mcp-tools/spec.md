## ADDED Requirements

### Requirement: Typed MCP tools
MCPDefinition SHALL produce an MCPDTO for each visible operation using its API metadata.

#### Scenario: List permitted tools
- **WHEN** a user lists tools
- **THEN** the catalog returns only permitted operations with their existing names, titles, descriptions, required path inputs and action hints
