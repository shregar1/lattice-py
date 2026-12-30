## ADDED Requirements

### Requirement: Factory-backed layer composition
The application SHALL assemble middleware through its factory and supply dependencies through the corresponding model, repository, service, orchestrator, utility, DTO and exception factories.

#### Scenario: Two application instances
- **WHEN** requests use different application dependencies
- **THEN** state and overrides remain local and newly constructed payloads and errors are independent

#### Scenario: Request lifecycle
- **WHEN** a request succeeds or fails
- **THEN** the stack preserves security checks, audit behavior, correlation and cleanup
