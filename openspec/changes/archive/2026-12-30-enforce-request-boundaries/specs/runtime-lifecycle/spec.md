## ADDED Requirements

### Requirement: Enforced request boundaries
Middleware SHALL reach repositories through services. Controllers SHALL own endpoint responses. Database statements in request processing SHALL run in repositories.

#### Scenario: Processing a protected operation
- **WHEN** a middleware policy or audit needs persisted information
- **THEN** the middleware calls a service which accesses the repository

#### Scenario: Completing an endpoint
- **WHEN** orchestration completes
- **THEN** the controller returns the public response without consulting storage directly

### Requirement: Declared operations and agent access
Business controllers SHALL use @api with an APIDTO. APIDefinitionDTO SHALL validate enabled operations. Agent tools SHALL require explicit permission.

#### Scenario: Duplicate operation
- **WHEN** two enabled definitions have the same operation ID or method and path
- **THEN** application assembly fails

#### Scenario: Disabled agent access
- **WHEN** a caller requests an operation without a permitted agent action
- **THEN** the operation is unavailable as an MCP tool
