## ADDED Requirements

### Requirement: Inherited layer logging
Factory, service, exception, dependency, decorator, model, repository, configuration, middleware and constant layers SHALL inherit ILayer.

#### Scenario: A model is logged
- **WHEN** a stored row has its own URN
- **THEN** the logging context uses the request URN and preserves the row identity

### Requirement: Application entry point
Lattice SHALL construct its FastAPI application using app.Application.

#### Scenario: Application initialization
- **WHEN** production startup, local startup or a test constructs Application
- **THEN** preserve the existing routes, lifecycle, configuration and dependency overrides

### Requirement: Package boundaries and conventions
Every Python package SHALL expose its local interface through __init__.py and define it in abstraction.py. Nested interfaces SHALL inherit their immediate parent interface.

#### Scenario: Checking an import block
- **WHEN** a Python source file is checked
- **THEN** require direct imports followed by standard-library from imports, third-party from imports and local from imports in sorted groups separated by blank lines

### Requirement: Request routing rules
The architecture rules SHALL document the responsibility of each layer and the mandatory inbound and outbound paths.

#### Scenario: Adding a use case
- **WHEN** a developer adds an endpoint
- **THEN** dispatch through middleware, controller validation, orchestration and services, restrict database operations to repositories using models, and return through the controller and middleware
