# Lattice engineering rules

These rules apply to new endpoints, changes to existing endpoints and code reviews. A working route that bypasses a boundary still needs correction. See the [annotated repository tree](#repository-structure) for where each responsibility belongs.

## Mandatory request and response flow

```text
Request
  → Application
    → middleware chain, in configured inbound order
      ├→ service → repository → model → database (policy and audit only)
      → controller and request validation
        → orchestrator
          ├→ service A → repository → model → database
          ├→ service B → repository → model → database
          ├→ services → utilities
          └→ utilities
        ← orchestrator result
      ← controller response
    ← middleware chain, in reverse order
  ← Application
Response
```

1. **Application.** Accept the ASGI request and invoke the configured middleware chain. Register the routes, dependencies, error handlers and application lifespan at assembly time. Keep business decisions out of startup.
2. **Middleware.** Establish correlation, verify the signed device credential, enforce transport policy, authenticate protected routes and attach the verified context. Middleware may call an injected service for authentication, throttling or audit. Only that service may reach a repository. Keep endpoint business logic in the normal controller path. Middleware can reject a request before controller dispatch. A rejection must still run applicable response and cleanup logic.
3. **Controller.** Own the endpoint contract. Validate path, query, headers and body using FastAPI and the request DTO. Apply the route's access policy, map validated input into the orchestrator contract and call the orchestrator. Never call a repository or database directly.
4. **Orchestrator.** Coordinate one use case. Select and sequence the required services, combine their results, and use utilities directly when needed. A use case may use one or several services. Keep reusable business rules in services. Never bypass the service layer to access a repository, model or database.
5. **Service.** Implement a cohesive business operation. Enforce business invariants, authorize access to the resource and use injected repositories for persistence. Use utilities for supporting work. Do not call a controller or orchestrator, construct an HTTP response or execute SQL.
6. **Repository.** Own all database operations, including reads, writes, locks, transaction handling, queries and mapping between persistent records and service data. This applies to SQL and NoSQL stores. Use the injected model as the interface to the database. Keep the connection and storage-specific details inside this boundary.
7. **Model.** Define the persistent entity, its storage identity, columns or document fields, relationships, constraints and conversions. Models supply the repository's database contract. A service must never use a model to bypass a repository.
8. **Return path.** Repositories return typed results to services. Services return their results to the orchestrator, which returns a use-case result to the controller. The controller owns the response DTO, envelope, HTTP status and endpoint-specific headers. Map expected errors at this boundary. Never expose credentials, SQL, internal exception text or raw storage objects.
9. **Post-processing.** Return through the middleware chain in reverse order. Apply correlation and security headers, final status, timing, audit and cleanup. Release request-scoped resources on success, rejection, failure and cancellation. The application sends the final response.

**No shortcuts.** An injected dependency changes how a component is obtained. It never grants permission to skip a layer. Utilities must not hide database operations. Keep migrations and administrative commands separate from runtime requests. Do not put normal application queries into migrations.

## Repository structure

The comments identify the owner of each layer. Nested packages follow the same parent-to-child rule.

```text
lattice-pi/
├── main.py                 # Load settings and start the server
├── app.py                  # Build the FastAPI Application and register its lifespan
├── startup.py              # Initialize process logging and startup behavior
├── abstractions/           # Define ILayer and the shared contracts for each layer
├── configurations/         # Load and validate environment and runtime settings
├── constants/              # Name stable keys, codes, limits and policy values
├── middlewares/            # Apply request policy and response post-processing
├── controllers/            # Validate transport input and own the HTTP response
│   └── api/v1/             # Versioned HTTP operations
├── decorators/             # Declare reusable route metadata and policies
├── dependencies/           # Resolve injected collaborators in the correct scope
├── factories/              # Map known keys to implementation classes and instances
├── dtos/                   # Define validated contracts across boundaries
│   └── middleware/request_context/
│       ├── abstraction.py  # Shared correlation fields and validation
│       ├── pre.py          # Verified request context before authentication
│       ├── post.py         # Add trusted identity after authentication
│       └── __init__.py     # Export the public context types
├── orchestrator/           # Coordinate services and utilities for each use case
├── services/               # Implement business rules and resource authorization
├── repositories/           # Execute database operations via models
├── models/                 # Define persistent records, relationships and constraints
├── utilities/              # Provide reusable helpers without business-flow decisions
├── exceptions/             # Separate domain failures from HTTP error mapping
├── migrations/             # Upgrade existing schemas and data safely
├── agents/                 # Define agent integration contracts
├── configs/                # Store configuration documents without credentials
├── mcp_server/             # Expose tools through the authenticated MCP adapter
├── deploy/                 # Build and operate release packages
├── scripts/                # Run operational tools, simulations and checks
├── tests/                  # Mirror source packages and exercise their contracts
├── openspec/               # Record requirements, scenarios and change history
├── docs/                   # Explain design rules and procedures
├── Makefile                # Provide repeatable local commands
├── pyproject.toml          # Declare Python requirements and project configuration
└── uv.lock                 # Pin the resolved dependency set
```

## Package structure and inheritance

- Keep only `app.py`, `main.py` and `startup.py` as Python files in the repository root. Import `Application` from `app`. Put executable tools in `scripts/` and run them as modules. Remove superseded imports and update packaging, tests, documentation and operational commands together.
- Every Python package and subpackage, including test packages, must have `abstraction.py` and `__init__.py`. The shared root is `abstractions/abstraction.py`. Non-code directories such as assets, data, configuration documents and build artifacts do not become Python packages.
- Put the shared `<Name>Layer` in `abstractions/<name>.py`. Factory, service, exception, dependency, decorator, model, repository, configuration, middleware and constant layers inherit `ILayer`. Use singular names, including `ExceptionLayer` and `DependencyLayer`.
- Define the top-level interface in the matching package's `abstraction.py`. A nested interface inherits its immediate parent's interface. A concrete component inherits the most specific local interface. Preserve framework base classes and generic types where required.
- Expose the local interface with an explicit import and `__all__` in each package's `__init__.py`. Export intentionally public implementations there when needed. Keep initialization free of client construction, network calls and database work. Use a lazy export only to break an import cycle or defer an optional dependency.
- Test the complete chain. Checking only that the leaf inherits `ILayer` misses skipped intermediate interfaces.

```text
ILayer → FactoryLayer → IFactory → ModelFactory
ILayer → ModelLayer → IModel → Document
ILayer → ControllerLayer → IController → IAPIController → IV1Controller → UploadController
ILayer → OrchestratorLayer → IOrchestrator → IAPIOrchestrator → IV1Orchestrator → UploadOrchestrator
```

## Module-level docstrings in `__init__.py`

Every `__init__.py` must start with a package docstring before any imports. Use this template in place of the file-level template.

```python
"""Module description.

Longer description of what this module does and how to use it.

File:
    __init__.py: Exposes the package's public functions.
    addition.py: Defines the add function.

Example:
    >>> from arithmetic import add
    >>> add(1, 2)
    3
"""
```

- **File** lists each Python file directly in the package, including `__init__.py`, with a short description of its responsibility. Nested packages document their own files.
- **Example** demonstrates the package's public interface using its actual import path and expected output. Write `None.` if the package exposes no usable example.
- Replace placeholder descriptions and names. Update the file list and example when the package changes.

## File-level docstrings

Every Python file except `__init__.py` must begin with a module docstring as its first statement, before any imports. Start with a one-sentence description, then explain what the module does and how to use it. Keep the following section names and order.

```python
"""Add two integers.

Use my_function for a single calculation or Adder for repeated calls.
Omit the second argument to use DEFAULT_INCREMENT.

Class:
    Adder: Adds an increment to an integer.

Method:
    my_function(value, increment) (int): Return the sum of the two integers.

Var:
    DEFAULT_INCREMENT (int): Increment used when the caller omits it.

Example:
    >>> from mymodule import my_function
    >>> my_function(1, 2)
    3
"""
```

- **Class** lists public classes and their responsibilities.
- **Method** lists public module-level functions with their signatures, return types and purpose. Document methods belonging to a class in that class's docstring.
- **Var** lists public module-level variables and constants with their types and meanings.
- **Example** shows a minimal import and use of the module in Python doctest format with expected output.
- Use the actual module path and public names. Write `None.` under any section that does not apply. Update the docstring whenever the module's public interface changes.

## Class-level docstrings

Every Python class must have a docstring as its first statement. Start with a one-sentence summary. Add a longer paragraph only when it helps explain the class's purpose, constraints or behavior. Keep the following sections in order.

```python
class MyClass:
    """Short description.

    Longer description if needed.

    Attributes:
        attr1 (int): First value supplied at construction.
        attr2 (int): Second value supplied at construction.

    Methods:
        total() (int): Return the sum of both values.

    Example:
        >>> obj = MyClass(1, 2)
        >>> obj.attr1
        1
        >>> obj.total()
        3
    """
```

- **Attributes** lists public attributes with their types and meanings.
- **Methods** lists public methods with their signatures, return types in parentheses and a short description of each operation. Omit `self` and `cls` from signatures.
- **Example** shows a minimal, reproducible use of the class with expected output in Python doctest format.
- Write `None.` under a section that does not apply. Replace placeholders and keep the docstring aligned with the public interface.

## Function and method docstrings

Use the following template for functions and methods, including `__init__`. Document constructor parameters on `__init__`. Its return type is `None`.

```python
def example(param1, param2):
    """Short description.

    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.

    Returns:
        type: Description of return value.

    Raises:
        ExceptionType: When this can happen.
    """
```

- **Args** lists parameter names, types and purposes, including injected dependencies. Omit `self` and `cls`.
- **Returns** describes the return type and value.
- **Raises** lists each expected exception and its trigger.
- Write `None.` under a section that does not apply.

## Docstring validation

Run `make check-docstrings` from the repository root. The same check runs in `make check`. It reads tracked and new Python sources, including tests, and reports locations for malformed sections, stale package file lists, missing public classes or methods, and mismatched argument names.

The [documentation DTOs](../dtos/docstrings/) use the existing DTO dependency and factory. Resolve the appropriate schema and call `from_docstring` with the raw or cleaned Python docstring. A section containing `None.` becomes an empty mapping for inventories or `None` for an absent example or return value.

| Source | DTO | Ordered headings |
|---|---|---|
| Package initializer | `ModuleDocstringDTO` | File, Example |
| Other Python file | `FileDocstringDTO` | Class, Method, Var, Example |
| Class | `ClassDocstringDTO` | Attributes, Methods, Example |
| Function or method | `MethodDocstringDTO` | Args, Returns, Raises |

Review the meaning of descriptions and run relevant examples separately. The static checker does not execute examples or infer the complete set of exceptions raised by other layers.

## Python import order

Use three groups separated by exactly one blank line. Omit empty groups. Sort module paths lexicographically within each group, and sort imported names lexicographically within a statement. Keep aliases attached to their original names.

1. Put all direct `import` statements first, regardless of origin. Follow them with standard-library `from … import …` statements in the same group.
2. Put `from … import …` statements for installed third-party libraries in the second group.
3. Put project and relative `from … import …` statements in the last group.

```python
import base64
import json
from pathlib import Path
from uuid import UUID

from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from app import Application
from models.abstraction import IModel
```

Keep a module docstring first and any required `__future__` imports immediately after it. Preserve scope when sorting imports inside functions, type-checking guards and optional dependency blocks. Do not move a guarded import across executable code. Run `make sort-imports` to fix the order and `make check-imports` to verify it without editing files.

## Injection, storage and DTOs

- Resolve collaborators through dependencies and factories. Keep an explicit registry of allowed keys. Reject unknown keys. Ensure each persistent model has a repository and a model-factory binding. Pass the model to the repository through dependency resolution.
- Share configuration, connection pools and safe application resources through lifespan hooks. Scope caller-specific state to one request. Resolve caller-dependent model and repository bindings in the request scope. Never store caller identity on a shared instance.
- Keep DTOs specific to their boundary. Validate request data before orchestration and map service results into public response types. Use explicit conversions when a boundary changes ownership or meaning. Do not expose password hashes, bearer credentials, signing material or internal record data in responses.
- Keep persistent identity separate from request correlation. Use UUID URNs for record identity, preserve creation timestamps, update modification timestamps, and support deletion and metadata according to the schema. Apply migrations to existing data and test both new and upgraded stores.
- Enforce tenant scope and ownership for reads and writes. Keep atomic changes together. If a write fails, roll back or leave a recoverable state. Release owned resources in a context manager or `finally`. Translate exceptions only at a boundary that can add context or recover.

### Middleware, DTOs, utilities and exceptions

- Inject models into repositories through `ModelDependency` and `ModelFactory`. Inject repositories into services through `RepositoryDependency` and `RepositoryFactory`. Supply one or more services to an orchestrator through `ServiceDependency` and `ServiceFactory`. Supply the orchestrator to its controller through `OrchestratorDependency` and `OrchestratorFactory`.

- The application obtains its ordered middleware stack from `MiddlewareFactory`. Resolve each middleware through `MiddlewareDependency` and the factory registry. Keep registration order and constructor wiring together in the factory. Establish request context before access checks and unwind the stack in reverse order on success and rejection.
- Inject every service used by middleware through `ServiceDependency`, which resolves it through `ServiceFactory`. Apply the same rule to each service used by an orchestrator. Middleware may reach repositories only through services. Never instantiate a service inside middleware or pass it a repository.
- Every layer that constructs a DTO must obtain its type through `DTODependency` and `DTOFactory`. This includes middleware contexts, API declarations, request schemas, controller inputs, orchestrator results, service commands, repository records and response envelopes. Keep request types visible to FastAPI and validate bodies before dispatch. Pass existing typed values through unchanged where appropriate. Cache type resolution only. Create a fresh DTO for each payload.
- Orchestrators, services, middleware, repositories, controllers and other utilities may consume utilities. Resolve each through `UtilityDependency` and `UtilityFactory`. Keep dependency graphs acyclic. Do not use utilities to bypass authorization, service orchestration or repository boundaries. Share budgets within the owning application. Keep caller-specific state within its request.
- Obtain a fresh application or HTTP exception from `ExceptionFactory` through the exception dependency wherever a layer raises one. Raise the returned exception at the failure site. Services, repositories, orchestrators and utilities raise application errors. Controllers translate these into safe HTTP errors. Middleware may reject a request directly at the transport boundary. Preserve retry headers and chain the original cause unless suppressing sensitive details. Never reuse exception instances or expose raw exception messages.
- Test the effective middleware order, service identity, DTO and utility overrides, exception translation and cleanup on rejected requests. Verify factory and dependency events under the request URN. Stack construction and application resource setup belong to startup.

## Request context and logging

- Require exactly one valid `X-Reference-ID` and one verified `X-Device-Fingerprint` for HTTP requests. Verify the versioned HMAC credential in request-context middleware before dispatch. Reject missing, duplicate, malformed or forged credentials. A signed device credential proves issuance only. User authentication and authorization remain required.
- Use only the standard optional `Idempotency-Key` header for retries. Do not treat `X-Idempotency-Key` as an alias. Scope replay records to the caller, operation and intended request. An identical retry must not repeat a completed write. Reject a key reused with a conflicting payload and prevent concurrent duplicates.
- Build a validated pre-authentication DTO with the request and reference identifiers, masked fingerprint and optional masked retry key. Build the post-authentication DTO from the same verified fields and trusted identity. Never accept an identity or tenant override from arbitrary headers.
- Keep `request_id`, `reference_id`, `user_id`, `user_type_id` and other internal IDs where required for application logic and compatibility. Never bind fields ending in `_id` to logs. Keep the HTTP response headers `X-Transaction-ID`, `X-Transaction-URN`, `X-Reference-ID` and `X-Reference-URN`. Preserve the transaction URN through one attempt and create a new one for a retry.
- Bind `urn`, `reference_urn`, `idempotency_key`, `device_fingerprint`, `user_urn`, `user_type_code` and `tenant_urn` centrally. Use a dash for unavailable log values. Use keyed digests for the retry key and fingerprint. Never log their raw values, signing secrets, authorization headers, passwords or full request bodies.
- Emit a start and a completion event for each major operation, including factories and dependencies. Record the layer, operation, parent, outcome and elapsed time. Preserve correlation through worker threads and asynchronous calls. Reset context when the request ends. Bind authenticated values at emission time so stages that span authentication log the correct final identity.

## Lattice-specific rules

- Preserve `tenant_urn` from the verified token exactly. A missing claim stays unset. Never copy `user_urn` into it. Use `sub` for the user URN and the trusted role claim for `user_type_code`.
- Keep `LATTICE_DEVICE_HMAC_KEY` private to trusted provisioning and the server. Supply only issued credentials to clients. Never send them to an external sign-in provider.
- For uploads, bind retries to the tenant, owner, document URN, normalized filename and file bytes. A matching success can replay for 24 hours without another upload. Preserve the duplicate-document guard after expiry.
- Keep the API, MCP integration and optional backing services independently configurable. Test both injected dependencies and application-owned clients. Close only resources owned by the application.
- Run `make lint format-check` and `make adversarial`. The latter runs pytest, strict simulation and 100 adversarial upload cases. Verify that the built wheel includes `app.py` and can construct the application outside the checkout.

## Verification and review

- Update the active OpenSpec change and affected requirement scenarios for multi-file changes. Keep documentation, package exports, commands and tests synchronized.
- Mirror the source package layout under `tests/`. Use one test class per class-based test file. Cover success, validation failures, authentication, authorization, dependency overrides, tenant isolation, error translation, cleanup and concurrent requests.
- Validate package inheritance and exports, import order and schema compatibility. Check actual log bindings as well as rendered output. Exercise invalid signatures, missing headers, safe replay and conflicting retries.
- Run `make check-imports` and `make adversarial` locally. Record the result and investigate failures. Use temporary stores and test credentials. Keep live data and credentials out of source control.

## API definitions and decorators

- Declare each business operation once as an `APIDTO` under `constants/api/definition/`. Name it on `APIDefinition`. Declare the method, path, operation ID, request and response types, success status, caller policy and agent policy together. Keep public access explicit.
- Apply exactly one `@api(APIDefinition.OPERATION)` to the controller's `handle` method. Put `@timer("controller")` immediately below `@api(...)` so timing covers handler success and failure exactly once. Preserve the function signature and async behavior with `functools.wraps`. Put operation dependencies on the decorator. Derive registration, OpenAPI and access checks from the same definition. Do not hard-code a parallel route list in middleware or redeclare a business route with a framework decorator.
- Validate the enabled collection with `APIDefinitionDTO` at startup. Reject duplicate operation IDs or method and path pairs. Check that registered handlers match enabled declarations. Test missing and duplicate definitions, access denial and OpenAPI compatibility when changing a route.
- Keep decorators in `decorators/` and export the public decorator there. A decorator attaches metadata or handles shared instrumentation. It must never query storage, decide business outcomes or construct a response envelope.

## MCP and agent access

- Treat user permissions and agent grants as separate requirements. `AccessDTO` defines read, write and delete capabilities. `AgentAccessDTO` selects an operation's action and blocked agents. An absent action, unsupported action, blocked identity or missing capability denies tool access. Never expose login as a tool.
- Generate tools only from enabled definitions with a supported input schema. Apply the agent's allowed tags, capabilities and user permissions when listing tools and again on invocation. Reject unknown tools, undeclared parameters and paths outside the declared operation. Restrict tool counts and validate arguments before dispatch.
- Forward calls through the authenticated API. Verify the MCP and agent credentials and bind the agent to the authenticated identity. Never accept an agent name as proof of identity. Preserve request context, tenant isolation, audit and replay protection. Never pass credentials to a model or write them to logs.
- Lattice enables the optional `@api(DOCUMENT_METADATA)` declaration only with document reads enabled. Keep its API and MCP configuration aligned. Only authorized readers may use this metadata tool. Upload remains unavailable to agents. See [MCP configuration](mcp.md).
- Infrastructure probes use the health router separately and must never enter the agent registry.

## Boundary checks

The [upload controller](../controllers/api/v1/upload.py) builds the envelope after orchestration. The [metadata service](../services/metadata.py) checks owner and tenant. [Staff audit middleware](../middlewares/logging/staff_access_log.py) awaits the [audit service](../services/staff_access.py) before forwarding a successful private response. An audit failure must prevent disclosure. [Readiness checks](../services/readiness.py) use the service path. Keep storage binding, retention and snapshot queries in [repositories](../repositories/). The PostgreSQL driver supplies generic connection and execution primitives. Only repositories may choose application queries. See the [boundary tests](../tests/test_request_boundaries.py).

## File reference

Expand a section for file-level responsibilities. Paths are relative to the repository root. The index excludes ignored and generated local files.

<details>
<summary>Root files (9)</summary>

```text
.env.example  # Sample environment variable names
.gitignore  # Exclude generated output and local secrets
Makefile  # Reproducible commands for development and verification
README.md  # Setup, API examples and local verification
app.py  # Construct the FastAPI application, routes, handlers and middleware
main.py  # Start the ASGI service with runtime configuration
pyproject.toml  # Python dependencies and project settings
startup.py  # Configure logging and startup behavior
uv.lock  # Exact dependency versions

```

</details>

<details>
<summary>.github (3)</summary>

```text
.github/workflows/checks.yml  # Automate checks
.github/workflows/performance.yml  # Check HTTP load and compression
.github/workflows/release.yml  # Automate release

```

</details>

<details>
<summary>abstractions (25)</summary>

```text
abstractions/__init__.py  # Export ILayer and shared layer types
abstractions/abstraction.py  # Provide shared layer context and URN-based logging
abstractions/agent.py  # Implement AgentLayer
abstractions/column.py  # Implement ColumnOptions
abstractions/column_check.py  # Implement ColumnCheck, CheckedType
abstractions/configuration.py  # Implement ConfigurationLayer, StoredConfigurationLayer
abstractions/constant.py  # Implement ConstantLayer
abstractions/controller.py  # Implement ControllerLayer
abstractions/decorator.py  # Implement DecoratorLayer
abstractions/dependency.py  # Implement DependencyLayer, Scope
abstractions/deployment.py  # Implement DeploymentLayer
abstractions/dto.py  # Implement DTOLayer
abstractions/exception.py  # Implement ExceptionLayer
abstractions/factory.py  # Implement FactoryLayer
abstractions/mcp_server.py  # Implement MCPServerLayer
abstractions/middleware.py  # Implement MiddlewareLayer
abstractions/migration.py  # Implement MigrationLayer
abstractions/model.py  # Implement ModelLayer
abstractions/orchestrator.py  # Implement OrchestratorLayer
abstractions/repository.py  # Implement RepositoryLayer, SQLRepositoryLayer
abstractions/router.py  # Provide add_api, with_status
abstractions/script.py  # Implement ScriptLayer
abstractions/service.py  # Implement ServiceLayer, RequestServiceLayer
abstractions/test.py  # Implement TestLayer
abstractions/utility.py  # Implement UtilityLayer

```

</details>

<details>
<summary>agents (2)</summary>

```text
agents/__init__.py  # Export IAgent
agents/abstraction.py  # Define IAgent from AgentLayer

```

</details>

<details>
<summary>configs (5)</summary>

```text
configs/app/.gitkeep  # Keep the directory in version control
configs/auth/.gitkeep  # Keep the directory in version control
configs/cache/.gitkeep  # Keep the directory in version control
configs/database/.gitkeep  # Keep the directory in version control
configs/notification/.gitkeep  # Keep the directory in version control

```

</details>

<details>
<summary>configurations (11)</summary>

```text
configurations/__init__.py  # Export IConfiguration, IStoredConfiguration
configurations/abstraction.py  # Define IConfiguration from ConfigurationLayer, IStoredConfiguration from StoredConfigurationLayer
configurations/auth/__init__.py  # Export IAuthConfiguration
configurations/auth/abstraction.py  # Define IAuthConfiguration from IStoredConfiguration
configurations/auth/agent.py  # Configure AgentConfiguration
configurations/database/__init__.py  # Export IDatabaseConfiguration
configurations/database/abstraction.py  # Define IDatabaseConfiguration from IStoredConfiguration
configurations/notification/__init__.py  # Export INotificationConfiguration
configurations/notification/abstraction.py  # Define INotificationConfiguration from IStoredConfiguration
configurations/runtime.py  # Configure Settings
configurations/store.py  # Configure ConfigStore
configurations/transport.py  # Bound accepted sockets and pace retries

```

</details>

<details>
<summary>constants (98)</summary>

```text
constants/__init__.py  # Export IConstant
constants/abstraction.py  # Define IConstant from ConstantLayer
constants/api/__init__.py  # Export IAPIConstant
constants/api/abstraction.py  # Define IAPIConstant from IConstant
constants/api/action.py  # Declare APIAction
constants/api/agent_access.py  # Declare APIAgentAccess
constants/api/agent_action.py  # Declare AgentAction
constants/api/base_url.py  # Declare APIBaseURL
constants/api/content_type.py  # Declare APIContentType
constants/api/definition/__init__.py  # Export IDefinitionAPIConstant
constants/api/definition/abstraction.py  # Define IDefinitionAPIConstant from IAPIConstant
constants/api/definition/document.py  # Declare DocumentAPI
constants/api/definition/metadata.py  # Define DOCUMENT_READ_ENV, DOCUMENT_METADATA
constants/api/definition/responses.py  # Declare APIResponses
constants/api/description/__init__.py  # Export IDescriptionAPIConstant
constants/api/description/abstraction.py  # Define IDescriptionAPIConstant from IAPIConstant
constants/api/description/document.py  # Declare DocumentDescription
constants/api/envelope.py  # Declare APIResponseField
constants/api/message.py  # Declare APIMessage
constants/api/operation_key.py  # Declare APIOperationKey
constants/api/path.py  # Declare APIPath
constants/api/resource.py  # Declare APIResource
constants/api/response_key.py  # Declare APIResponseKey
constants/api/size.py  # Declare APISize
constants/api/status.py  # Declare APIStatus
constants/api/summary.py  # Declare APISummary
constants/api/tag.py  # Declare APITag
constants/api/user.py  # Declare APIUser
constants/api/version.py  # Declare APIVersion
constants/auth.py  # Declare Auth
constants/config/__init__.py  # Export IConfigurationConstant
constants/config/abstraction.py  # Define IConfigurationConstant from IConstant
constants/config/auth/__init__.py  # Export IAuthConfigurationConstant
constants/config/auth/abstraction.py  # Define IAuthConfigurationConstant from IConfigurationConstant
constants/config/auth/agent.py  # Declare AgentConfig
constants/config/database/__init__.py  # Export IDatabaseConfigurationConstant
constants/config/database/abstraction.py  # Define IDatabaseConfigurationConstant from IConfigurationConstant
constants/config/notification/__init__.py  # Export INotificationConfigurationConstant
constants/config/notification/abstraction.py  # Define INotificationConfigurationConstant from IConfigurationConstant
constants/context.py  # Declare Context
constants/cors.py  # Declare CORS
constants/db/__init__.py  # Export IDBConstant
constants/db/abstraction.py  # Define IDBConstant from IConstant
constants/db/limit.py  # Declare DBLimit
constants/disposable_email.py  # Declare DisposableEmail
constants/encoding/__init__.py  # Export IEncodingConstant
constants/encoding/abstraction.py  # Define IEncodingConstant from IConstant
constants/encoding/content_encoding.py  # Declare ContentEncoding
constants/encoding/encoding.py  # Declare Encoding
constants/environment.py  # Declare Environment
constants/exception/__init__.py  # Export IExceptionConstant
constants/exception/abstraction.py  # Define IExceptionConstant from IConstant
constants/exception/key.py  # Declare ExceptionKey
constants/exception/message.py  # Declare ExceptionMessage
constants/feature.py  # Declare Feature
constants/http/__init__.py  # Export IHTTPConstant
constants/http/abstraction.py  # Define IHTTPConstant from IConstant
constants/http/header.py  # Declare HTTPHeader
constants/http/method.py  # Declare HTTPMethod
constants/http/status.py  # Declare HTTPStatus
constants/jwt.py  # Declare JWT
constants/layer/__init__.py  # Export ILayerConstant
constants/layer/abstraction.py  # Define ILayerConstant from IConstant
constants/layer/agent.py  # Declare Agent
constants/layer/configuration.py  # Declare Configuration
constants/layer/exception.py  # Declare HTTPException
constants/layer/middleware.py  # Declare Middleware
constants/layer/model.py  # Declare Model
constants/layer/orchestrator.py  # Declare Orchestrator
constants/layer/repository.py  # Declare Repository
constants/layer/service.py  # Declare Service
constants/layer/utility.py  # Declare Utility
constants/llm.py  # Declare LLMProvider, ModelProvider, ModelType
constants/llm_model.py  # Declare LLMModels
constants/log.py  # Declare Log
constants/lookup/__init__.py  # Export ILookupConstant
constants/lookup/abstraction.py  # Define ILookupConstant from IConstant
constants/lookup/user_type.py  # Declare UserType
constants/mcp.py  # Declare MCPSetting, MCP
constants/mcp_definition.py  # Declare MCPDefinition
constants/middleware/__init__.py  # Export IMiddlewareConstant
constants/middleware/abstraction.py  # Define IMiddlewareConstant from IConstant
constants/middleware/agent.py  # Declare AgentAccess
constants/middleware/blacklist.py  # Declare BlacklistType, Blacklist
constants/middleware/cache.py  # Declare ConditionalCache
constants/middleware/compression.py  # Declare Compression
constants/middleware/exception.py  # Declare UnhandledException
constants/middleware/header.py  # Declare MiddlewareHeader
constants/middleware/payload_size.py  # Declare PayloadSize
constants/middleware/pii.py  # Declare PIIRedaction
constants/middleware/rate_limit.py  # Declare RateLimit
constants/middleware/websocket.py  # Declare WebSocketLimit, WebSocketClose
constants/middleware/whitelist.py  # Declare Whitelist
constants/mongo.py  # Declare MongoCollection, MongoSetting
constants/page.py  # Declare Page
constants/regex.py  # Declare Regex
constants/request_headers.py  # Provide parse_headers, verified_headers, correlation_headers and others
constants/request_list.py  # Declare RequestList

```

</details>

<details>
<summary>controllers (12)</summary>

```text
controllers/__init__.py  # Export IController
controllers/abstraction.py  # Define IController from ControllerLayer
controllers/api/__init__.py  # Export IAPIController
controllers/api/abstraction.py  # Define IAPIController from IController
controllers/api/v1/__init__.py  # Export IV1Controller
controllers/api/v1/abstraction.py  # Define IV1Controller from IAPIController
controllers/api/v1/metadata.py  # Implement MetadataController
controllers/api/v1/upload.py  # Implement UploadController
controllers/health/__init__.py  # Export IHealthController
controllers/health/abstraction.py  # Define IHealthController from IController
controllers/health/metrics.py  # Implement MonitoringMiddleware
controllers/health/routes.py  # Provide health, ready

```

</details>

<details>
<summary>decorators (4)</summary>

```text
decorators/__init__.py  # Export IDecorator
decorators/abstraction.py  # Define IDecorator from DecoratorLayer
decorators/api.py  # Implement APIDecorator
decorators/timer.py  # Implement TimerDecorator

```

</details>

<details>
<summary>dependencies (12)</summary>

```text
dependencies/__init__.py  # Expose dependencies package API
dependencies/abstraction.py  # Define IDependency from DependencyLayer
dependencies/agent.py  # Resolve AgentDependency
dependencies/configuration.py  # Resolve ConfigurationDependency
dependencies/dto.py  # Resolve DTODependency
dependencies/exception.py  # Resolve ExceptionDependency
dependencies/middleware.py  # Resolve MiddlewareDependency
dependencies/model.py  # Resolve ModelDependency
dependencies/orchestrator.py  # Resolve OrchestratorDependency
dependencies/repository.py  # Resolve RepositoryDependency
dependencies/service.py  # Resolve ServiceDependency
dependencies/utility.py  # Resolve UtilityDependency

```

</details>

<details>
<summary>deploy (17)</summary>

```text
deploy/__init__.py  # Export IDeployment
deploy/abstraction.py  # Define IDeployment from DeploymentLayer
deploy/build.sh  # Build a versioned release bundle
deploy/lattice-backup.service  # Run lattice backup under systemd
deploy/lattice-backup.timer  # Schedule lattice backup
deploy/lattice-mcp.service  # Run lattice mcp under systemd
deploy/lattice-prune.service  # Run lattice prune under systemd
deploy/lattice-prune.timer  # Schedule lattice prune
deploy/lattice-reconcile.service  # Run lattice reconcile under systemd
deploy/lattice-reconcile.timer  # Schedule lattice reconcile
deploy/lattice.service  # Run lattice under systemd
deploy/monitoring/lattice-dashboard.json  # Visualize service health metrics
deploy/monitoring/lattice.rules.test.yml  # Check monitoring alert conditions
deploy/monitoring/lattice.rules.yml  # Evaluate service health alerts
deploy/monitoring/prometheus.yml  # Configure metrics collection
deploy/nginx.conf  # Configure reverse proxy behavior
deploy/release.py  # Provide run, require_host, require_managed and others

```

</details>

<details>
<summary>docs (5)</summary>

```text
docs/backup.md  # Backup procedures
docs/mcp.md  # Mcp procedures
docs/monitoring.md  # Monitoring procedures
docs/release.md  # Release procedures
docs/rules.md  # Architecture, coding rules and package map

```

</details>

<details>
<summary>dtos (85)</summary>

```text
dtos/__init__.py  # Export IDTO
dtos/abstraction.py  # Define IDTO from DTOLayer
dtos/agent/__init__.py  # Export IAgentDTO
dtos/agent/abstraction.py  # Define IAgentDTO from IDTO
dtos/configuration/__init__.py  # Export IConfigurationDTO
dtos/configuration/abstraction.py  # Define IConfigurationDTO from IDTO
dtos/configuration/auth/__init__.py  # Export IAuthConfigurationDTO
dtos/configuration/auth/abstraction.py  # Define IAuthConfigurationDTO from IConfigurationDTO
dtos/configuration/auth/agent.py  # Validate AgentCredentialDTO, AgentConfigurationDTO
dtos/configuration/database/__init__.py  # Export IDatabaseConfigurationDTO
dtos/configuration/database/abstraction.py  # Define IDatabaseConfigurationDTO from IConfigurationDTO
dtos/configuration/notification/__init__.py  # Export INotificationConfigurationDTO
dtos/configuration/notification/abstraction.py  # Define INotificationConfigurationDTO from IConfigurationDTO
dtos/db/__init__.py  # Export IDBDTO
dtos/db/abstraction.py  # Define IDBDTO from IDTO
dtos/docstrings/__init__.py  # Export the four documentation DTOs and shared parser
dtos/docstrings/abstraction.py  # Parse section headings and validate common documentation fields
dtos/docstrings/class_level.py  # Describe public attributes and methods
dtos/docstrings/file.py  # Validate module classes, functions, variables and examples
dtos/docstrings/method.py  # Validate function parameters, returns and exceptions
dtos/docstrings/module.py  # Validate the files and example for a package initializer
dtos/mcp/__init__.py  # Export IMCPDTO
dtos/mcp/abstraction.py  # Define IMCPDTO from IDTO
dtos/mcp/grant.py  # Validate MCPGrantDTO
dtos/mcp/setting.py  # Validate MCPSettingDTO
dtos/mcp/tool.py  # Validate MCPDTO
dtos/middleware/__init__.py  # Export IMiddlewareDTO
dtos/middleware/abstraction.py  # Define IMiddlewareDTO from IDTO
dtos/middleware/access.py  # Validate AccessDTO
dtos/middleware/agent.py  # Validate AgentAccessDTO
dtos/middleware/api.py  # Validate APIDTO
dtos/middleware/api_definition.py  # Validate APIDefinitionDTO
dtos/middleware/description.py  # Validate APIDescriptionDTO
dtos/middleware/field.py  # Provide one_of
dtos/middleware/path.py  # Validate APIPathDTO
dtos/middleware/payload/__init__.py  # Export IPayloadMiddlewareDTO
dtos/middleware/payload/abstraction.py  # Define IPayloadMiddlewareDTO from IMiddlewareDTO
dtos/middleware/payload/size.py  # Validate PayloadSizeDTO
dtos/middleware/rate_limit/__init__.py  # Export IRateLimitMiddlewareDTO
dtos/middleware/rate_limit/abstraction.py  # Define IRateLimitMiddlewareDTO from IMiddlewareDTO
dtos/middleware/rate_limit/limit.py  # Validate RateLimitDTO
dtos/middleware/rate_limit/rule.py  # Validate RateLimitRuleDTO
dtos/middleware/request_context/__init__.py  # Export RequestContext, PreRequestContext, PostRequestContext
dtos/middleware/request_context/abstraction.py  # Define RequestContext from IMiddlewareDTO
dtos/middleware/request_context/abstrction.py  # Expose the request context under its alternate spelling
dtos/middleware/request_context/post.py  # Validate PostRequestContext
dtos/middleware/request_context/pre.py  # Validate PreRequestContext
dtos/middleware/whitelist/__init__.py  # Export IWhitelistMiddlewareDTO
dtos/middleware/whitelist/abstraction.py  # Define IWhitelistMiddlewareDTO from IMiddlewareDTO
dtos/middleware/whitelist/condition.py  # Validate WhitelistConditionDTO
dtos/middleware/whitelist/rule.py  # Validate WhitelistRuleDTO
dtos/request/__init__.py  # Export IRequestDTO
dtos/request/abstraction.py  # Define IRequestDTO from IDTO
dtos/request/document/__init__.py  # Export IDocumentRequestDTO
dtos/request/document/abstraction.py  # Define IDocumentRequestDTO from IRequestDTO
dtos/request/document/metadata.py  # Validate MetadataRequestDTO
dtos/request/document/upload.py  # Validate UploadDocumentRequestDTO
dtos/request/page.py  # Validate IPageRequestDTO
dtos/response/__init__.py  # Export IResponseDTO
dtos/response/abstraction.py  # Define IResponseDTO from IDTO
dtos/response/document/__init__.py  # Export IDocumentResponseDTO
dtos/response/document/abstraction.py  # Define IDocumentResponseDTO from IResponseDTO
dtos/response/document/upload.py  # Validate UploadDocumentResponseDTO
dtos/response/envelope.py  # Validate Envelope
dtos/service/__init__.py  # Export IServiceDTO
dtos/service/abstraction.py  # Define IServiceDTO from IDTO
dtos/service/llm/__init__.py  # Export ILLMServiceDTO
dtos/service/llm/abstraction.py  # Define ILLMServiceDTO from IServiceDTO
dtos/service/llm/input/__init__.py  # Export IInputLLMServiceDTO
dtos/service/llm/input/abstraction.py  # Define IInputLLMServiceDTO from ILLMServiceDTO
dtos/service/llm/input/generate.py  # Validate GenerateTextServiceInputDTO
dtos/service/llm/model.py  # Validate ModelDTO
dtos/service/llm/output/__init__.py  # Export IOutputLLMServiceDTO
dtos/service/llm/output/abstraction.py  # Define IOutputLLMServiceDTO from ILLMServiceDTO
dtos/service/llm/output/generate.py  # Validate GenerateTextServiceOutputDTO
dtos/simulation/__init__.py  # Export ISimulationDTO
dtos/simulation/abstraction.py  # Define ISimulationDTO from IDTO
dtos/simulation/case.py  # Validate CaseDTO, CaseResultDTO
dtos/simulation/field.py  # Provide field definitions
dtos/simulation/receive.py  # Validate ReceiveRequestDTO, ReceiveDisconnectDTO
dtos/simulation/scope.py  # Validate ASGIVersionDTO, ScopeDTO
dtos/simulation/send.py  # Validate SendStartDTO, SendBodyDTO
dtos/utility/__init__.py  # Export IUtilityDTO
dtos/utility/abstraction.py  # Define IUtilityDTO from IDTO
dtos/utility/feature.py  # Validate FeatureStatusDTO, StartupReportDTO
```

</details>

<details>
<summary>exceptions (22)</summary>

```text
exceptions/__init__.py  # Export IException
exceptions/abstraction.py  # Define IException from ExceptionLayer
exceptions/api/__init__.py  # Export IAPIException
exceptions/api/abstraction.py  # Define IAPIException from IException
exceptions/api/bad_input/__init__.py  # Export IBadInputException
exceptions/api/bad_input/abstraction.py  # Define IBadInputException from IAPIException
exceptions/api/not_found/__init__.py  # Export INotFoundException
exceptions/api/not_found/abstraction.py  # Define INotFoundException from IAPIException
exceptions/api/security/__init__.py  # Export ISecurityException
exceptions/api/security/abstraction.py  # Define ISecurityException from IAPIException
exceptions/app/__init__.py  # Export IAppException
exceptions/app/abstraction.py  # Define IAppException from IException
exceptions/app/auth/__init__.py  # Export IAuthException
exceptions/app/auth/abstraction.py  # Define IAuthException from IAppException
exceptions/app/configuration/__init__.py  # Export IConfigurationException
exceptions/app/configuration/abstraction.py  # Define IConfigurationException from IAppException
exceptions/app/errors.py  # Define ApplicationError, BadInputException, UnauthorizedException and others
exceptions/http/__init__.py  # Export IHTTPException
exceptions/http/abstraction.py  # Define IHTTPException from IException
exceptions/http/column_value.py  # Define ColumnValueException
exceptions/http/errors.py  # Define HTTPException, BadInputException, UnauthorizedException and others
exceptions/http/still_in_use.py  # Define StillInUseException

```

</details>

<details>
<summary>factories (13)</summary>

```text
factories/__init__.py  # Export IFactory
factories/abstraction.py  # Define IFactory from FactoryLayer[T]
factories/agent.py  # Construct AgentFactory
factories/configuration.py  # Construct ConfigurationFactory
factories/dto.py  # Construct DTOFactory
factories/exception.py  # Construct ExceptionFactory
factories/llm.py  # Construct LLMFactory
factories/middleware.py  # Construct MiddlewareFactory
factories/model.py  # Construct ModelFactory
factories/orchestrator.py  # Construct OrchestratorFactory
factories/repository.py  # Construct RepositoryFactory
factories/service.py  # Construct ServiceFactory
factories/utility.py  # Construct UtilityFactory

```

</details>

<details>
<summary>mcp_server (11)</summary>

```text
mcp_server/__init__.py  # Export IMCPServer
mcp_server/__main__.py  # Launch mcp server as a module
mcp_server/abstraction.py  # Define IMCPServer from MCPServerLayer
mcp_server/auth.py  # Implement GrantToken, SignInProvider
mcp_server/backend.py  # Implement SignInRefused, BackendUnavailable, Backend and others
mcp_server/codes.py  # Implement GrantCode, AuthorizationCodes
mcp_server/seal.py  # Implement Seal
mcp_server/server.py  # Implement MCPServer
mcp_server/sign_in.py  # Implement SignInPage
mcp_server/templates/sign_in.html  # Render the MCP sign-in form
mcp_server/tools.py  # Implement ToolError, ToolCatalog

```

</details>

<details>
<summary>middlewares (41)</summary>

```text
middlewares/__init__.py  # Export IMiddleware, IValidationMiddleware
middlewares/abstraction.py  # Define IMiddleware from MiddlewareLayer
middlewares/access/__init__.py  # Export IAccessMiddleware
middlewares/access/abstraction.py  # Define IAccessMiddleware from IMiddleware
middlewares/access/agent.py  # Implement AgentAccessMiddleware
middlewares/access/blacklist.py  # Implement BlacklistMiddleware
middlewares/access/rate_limit.py  # Implement _Budget, _Window, RateLimitMiddleware
middlewares/access/whitelist.py  # Implement WhitelistMiddleware
middlewares/auth/__init__.py  # Export IAuthMiddleware
middlewares/auth/abstraction.py  # Define IAuthMiddleware from IMiddleware
middlewares/auth/jwt.py  # Implement JWTAuthenticationMiddleware
middlewares/encryption/__init__.py  # Export IEncryptionMiddleware
middlewares/encryption/abstraction.py  # Define IEncryptionMiddleware from IMiddleware
middlewares/encryption/ecdh.py  # Implement ECDHDecryptionMiddleware
middlewares/exception.py  # Implement ExceptionMiddleware
middlewares/logging/__init__.py  # Export ILoggingMiddleware
middlewares/logging/abstraction.py  # Define ILoggingMiddleware from IMiddleware
middlewares/logging/staff_access_log.py  # Implement StaffAccessLogMiddleware
middlewares/logging/transaction_log.py  # Implement TransactionLogMiddleware
middlewares/request/__init__.py  # Export IRequestMiddleware
middlewares/request/abstraction.py  # Define IRequestMiddleware from IMiddleware
middlewares/request/concurrency.py  # Bound active HTTP requests
middlewares/request/context.py  # Implement RequestContextMiddleware
middlewares/request/path.py  # Implement PathMiddleware
middlewares/request/payload_size.py  # Implement PayloadRejected, BodyCounter, MultipartCounter and others
middlewares/request/upload_concurrency.py  # Implement UploadConcurrencyMiddleware
middlewares/response/__init__.py  # Export IResponseMiddleware
middlewares/response/abstraction.py  # Define IResponseMiddleware from IMiddleware
middlewares/response/cache.py  # Implement ConditionalCacheMiddleware
middlewares/response/compression.py  # Implement CompressionMiddleware
middlewares/response/security_headers.py  # Implement SecurityHeadersMiddleware
middlewares/validation/__init__.py  # Export IValidationMiddleware
middlewares/validation/abstraction.py  # Define IValidationMiddleware from IMiddleware
middlewares/validation/injection.py  # Implement InjectionValidationMiddleware
middlewares/validation/pii.py  # Implement PIIRedactionMiddleware
middlewares/validation/secret_leak.py  # Implement SecretLeakMiddleware
middlewares/websocket/__init__.py  # Export IWebsocketMiddleware
middlewares/websocket/abstraction.py  # Define IWebsocketMiddleware from IMiddleware
middlewares/websocket/context.py  # Implement WebSocketContextMiddleware
middlewares/websocket/exception.py  # Implement WebSocketExceptionMiddleware
middlewares/websocket/message.py  # Implement WebSocketMessageMiddleware
middlewares/websocket/origin.py  # Implement WebSocketOriginMiddleware

```

</details>

<details>
<summary>migrations (9)</summary>

```text
migrations/.gitkeep  # Keep the directory in version control
migrations/0001_document.sql  # Define or migrate document
migrations/0002_upload_attempt.sql  # Define or migrate upload attempt
migrations/0003_storage_integrity.sql  # Define or migrate storage integrity
migrations/0004_middleware_logs.sql  # Define or migrate middleware logs
migrations/0005_upload_replay.sql  # Define or migrate upload replay
migrations/__init__.py  # Export IMigration
migrations/__main__.py  # Launch migrations as a module
migrations/abstraction.py  # Define IMigration from MigrationLayer

```

</details>

<details>
<summary>models (8)</summary>

```text
models/__init__.py  # Export IModel
models/abstraction.py  # Define IModel from ModelLayer
models/blacklist.py  # Model Blacklist
models/document.py  # Model Document
models/fields.py  # Model IModelField, IntegerField, SmallIntegerField and others
models/lookup/__init__.py  # Export ILookupModel
models/lookup/abstraction.py  # Define ILookupModel from IModel
models/middleware_log.py  # Provide middleware log definitions

```

</details>

<details>
<summary>openspec (110)</summary>

```text
openspec/changes/add-logging-middleware/.openspec.yaml  # Change metadata
openspec/changes/add-logging-middleware/design.md  # Implementation decisions
openspec/changes/add-logging-middleware/proposal.md  # Scope and motivation
openspec/changes/add-logging-middleware/specs/middleware-logging/spec.md  # Requirements and testable scenarios
openspec/changes/add-logging-middleware/tasks.md  # Implementation checklist
openspec/changes/archive/.gitkeep  # Keep the directory in version control
openspec/changes/archive/2026-12-26-harden-release-and-recovery/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-26-harden-release-and-recovery/design.md  # Implementation decisions
openspec/changes/archive/2026-12-26-harden-release-and-recovery/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-26-harden-release-and-recovery/specs/document-upload/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-harden-release-and-recovery/specs/release-operations/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-harden-release-and-recovery/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-harden-release-and-recovery/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-26-production-readiness/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-26-production-readiness/design.md  # Implementation decisions
openspec/changes/archive/2026-12-26-production-readiness/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-26-production-readiness/specs/document-upload/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-production-readiness/specs/provider-contracts/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-production-readiness/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-production-readiness/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-26-release-safety/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-26-release-safety/design.md  # Implementation decisions
openspec/changes/archive/2026-12-26-release-safety/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-26-release-safety/specs/document-upload/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-release-safety/specs/provider-contracts/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-release-safety/specs/release-operations/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-release-safety/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-26-release-safety/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-bind-urn-log-context/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-bind-urn-log-context/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-bind-urn-log-context/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-bind-urn-log-context/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-bind-urn-log-context/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-complete-lattice-injection/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-complete-lattice-injection/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-complete-lattice-injection/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-complete-lattice-injection/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-complete-lattice-injection/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-document-python-interfaces/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-document-python-interfaces/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-document-python-interfaces/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-document-python-interfaces/specs/python-documentation/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-document-python-interfaces/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-durable-mutation-replay/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-durable-mutation-replay/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-durable-mutation-replay/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-durable-mutation-replay/specs/document-upload/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-durable-mutation-replay/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-enforce-ingress-headers/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-enforce-ingress-headers/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-enforce-ingress-headers/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-enforce-ingress-headers/specs/release-operations/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-enforce-ingress-headers/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-enforce-request-boundaries/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-enforce-request-boundaries/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-enforce-request-boundaries/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-enforce-request-boundaries/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-enforce-request-boundaries/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-inherit-layer-context/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-inherit-layer-context/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-inherit-layer-context/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-inherit-layer-context/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-inherit-layer-context/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-production-safeguards/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-production-safeguards/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-production-safeguards/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-production-safeguards/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-production-safeguards/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-require-reference-id/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-require-reference-id/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-require-reference-id/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-require-reference-id/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-require-reference-id/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-retry-redis-shutdown/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-retry-redis-shutdown/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-retry-redis-shutdown/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-retry-redis-shutdown/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-retry-redis-shutdown/tasks.md  # Implementation checklist
openspec/changes/archive/2026-12-30-signed-request-context/.openspec.yaml  # Change metadata
openspec/changes/archive/2026-12-30-signed-request-context/design.md  # Implementation decisions
openspec/changes/archive/2026-12-30-signed-request-context/proposal.md  # Scope and motivation
openspec/changes/archive/2026-12-30-signed-request-context/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
openspec/changes/archive/2026-12-30-signed-request-context/tasks.md  # Implementation checklist
openspec/changes/close-parsing-and-ci-gaps/proposal.md  # Explain the parsing and CI fixes
openspec/changes/close-parsing-and-ci-gaps/specs/document-upload/spec.md  # Specify malformed Word archive handling
openspec/changes/close-parsing-and-ci-gaps/specs/release-operations/spec.md  # Specify the required CI checks
openspec/changes/close-parsing-and-ci-gaps/specs/runtime-lifecycle/spec.md  # Specify the client address behind proxies
openspec/changes/close-parsing-and-ci-gaps/tasks.md  # Track the parsing and CI fixes
openspec/changes/define-mcp-tools/.openspec.yaml  # Change metadata
openspec/changes/define-mcp-tools/design.md  # Implementation decisions
openspec/changes/define-mcp-tools/proposal.md  # Scope and motivation
openspec/changes/define-mcp-tools/specs/mcp-tools/spec.md  # Requirements and testable scenarios
openspec/changes/define-mcp-tools/tasks.md  # Implementation checklist
openspec/changes/group-middlewares/.openspec.yaml  # Change metadata
openspec/changes/group-middlewares/design.md  # Implementation decisions
openspec/changes/group-middlewares/proposal.md  # Scope and motivation
openspec/changes/group-middlewares/specs/middleware-organization/spec.md  # Requirements and testable scenarios
openspec/changes/group-middlewares/tasks.md  # Implementation checklist
openspec/changes/persist-middleware-logs/.openspec.yaml  # Change metadata
openspec/changes/persist-middleware-logs/design.md  # Implementation decisions
openspec/changes/persist-middleware-logs/proposal.md  # Scope and motivation
openspec/changes/persist-middleware-logs/specs/middleware-logging/spec.md  # Requirements and testable scenarios
openspec/changes/persist-middleware-logs/tasks.md  # Implementation checklist
openspec/config.yaml  # Specification workflow settings
openspec/specs/.gitkeep  # Keep the directory in version control
openspec/specs/document-upload/spec.md  # Requirements and testable scenarios
openspec/specs/provider-contracts/spec.md  # Requirements and testable scenarios
openspec/specs/python-documentation/spec.md  # Define the Python documentation and validation requirements
openspec/specs/release-operations/spec.md  # Requirements and testable scenarios
openspec/specs/runtime-lifecycle/spec.md  # Requirements and testable scenarios
```

</details>

<details>
<summary>orchestrator (9)</summary>

```text
orchestrator/__init__.py  # Export IOrchestrator
orchestrator/abstraction.py  # Define IOrchestrator from OrchestratorLayer
orchestrator/api/__init__.py  # Export IAPIOrchestrator
orchestrator/api/abstraction.py  # Define IAPIOrchestrator from IOrchestrator
orchestrator/api/v1/__init__.py  # Export IV1Orchestrator
orchestrator/api/v1/abstraction.py  # Define IV1Orchestrator from IAPIOrchestrator
orchestrator/api/v1/metadata.py  # Implement MetadataOrchestrator
orchestrator/api/v1/upload.py  # Implement UploadOrchestrator
orchestrator/readiness.py  # Implement ReadinessOrchestrator

```

</details>

<details>
<summary>repositories (12)</summary>

```text
repositories/__init__.py  # Export IRepository, ISQLRepository, IDocumentRepository
repositories/abstraction.py  # Define IRepository from RepositoryLayer, ISQLRepository from SQLRepositoryLayer
repositories/backup.py  # Implement BackupRepository
repositories/blacklist.py  # Implement BlacklistRepository
repositories/document.py  # Implement IDocumentRepository
repositories/local_upload.py  # Implement LocalDocuments
repositories/lookup/__init__.py  # Export ILookupRepository
repositories/lookup/abstraction.py  # Define ILookupRepository from ISQLRepository
repositories/middleware_log.py  # Implement MiddlewareLogRepository
repositories/retention.py  # Provide prune
repositories/storage_binding.py  # Implement StorageMismatch
repositories/upload.py  # Implement UploadRepository

```

</details>

<details>
<summary>scripts (24)</summary>

```text
scripts/.gitkeep  # Keep the directory in version control
scripts/__init__.py  # Export IScript
scripts/abstraction.py  # Define IScript from ScriptLayer
scripts/agent_key.py  # Implement AgentKey
scripts/backup.py  # Provide digest, file_digest, object_path and others
scripts/bind_storage.py  # Provide provision, main
scripts/check_docstrings.py  # Check source inventories and all four documentation formats
scripts/check_imports.py  # Check or fix import order within each Python scope
scripts/check_quotas.py  # Provide verify_quotas
scripts/import_configs.py  # Implement ConfigImporter
scripts/provision_blacklist.py  # Provide provision
scripts/prune_logs.py  # Provide main
scripts/reconcile_uploads.py  # Provide reconcile, main
scripts/release_identity.py  # Implement ReleaseIdentity
scripts/serve_release.py  # Start the production HTTP listener
scripts/simulation/__init__.py  # Export ISimulationScript
scripts/simulation/__main__.py  # Launch simulation as a module
scripts/simulation/abstraction.py  # Define ISimulationScript from IScript
scripts/simulation/journeys/__init__.py  # Export IJourney
scripts/simulation/journeys/abstraction.py  # Define IJourney from ISimulationScript
scripts/simulation/journeys/upload.py  # Implement UploadJourney
scripts/simulation/runner.py  # Implement SimulationRunner
scripts/smoke_wheel.py  # Provide main
scripts/timer_metrics.py  # Provide publish, main
scripts/verify_release.py  # Provide add_reference, production_settings, production_app and others
```

</details>

<details>
<summary>services (16)</summary>

```text
services/__init__.py  # Export IRequestService, IService
services/abstraction.py  # Define IService from ServiceLayer, IRequestService from RequestServiceLayer
services/llm/__init__.py  # Export ILLMClientService
services/llm/abstraction.py  # Define ILLMClientService from IRequestService
services/llm/anthropic.py  # Implement AnthropicClientService
services/llm/herogpu.py  # Implement HeroGPUClientService
services/llm/openai.py  # Implement OpenAIClientService
services/llm/openrouter.py  # Implement OpenRouterClientService
services/llm/vercel.py  # Implement VercelClientService
services/metadata.py  # Implement MetadataService
services/readiness.py  # Implement ReadinessService
services/repository/__init__.py  # Export IRepositoryService
services/repository/abstraction.py  # Define IRepositoryService from IRequestService
services/staff_access.py  # Implement StaffAccessService
services/transaction_log.py  # Implement TransactionLogWriter
services/upload.py  # Implement Storage, Records, UploadService

```

</details>

<details>
<summary>tests (201)</summary>

```text
tests/__init__.py  # Export ITest
tests/abstraction.py  # Define ITest from TestLayer
tests/abstractions/__init__.py  # Export ILayer and shared layer types
tests/abstractions/abstraction.py  # Define IAbstractionTest from ITest
tests/adversarial_uploads.py  # Test adversarial uploads
tests/agents/__init__.py  # Export IAgentTest
tests/agents/abstraction.py  # Define IAgentTest from ITest
tests/configurations/__init__.py  # Export IConfigurationTest
tests/configurations/abstraction.py  # Define IConfigurationTest from ITest
tests/configurations/auth/__init__.py  # Export IAuthConfigurationTest
tests/configurations/auth/abstraction.py  # Define IAuthConfigurationTest from IConfigurationTest
tests/configurations/database/__init__.py  # Export IDatabaseConfigurationTest
tests/configurations/database/abstraction.py  # Define IDatabaseConfigurationTest from IConfigurationTest
tests/configurations/notification/__init__.py  # Export INotificationConfigurationTest
tests/configurations/notification/abstraction.py  # Define INotificationConfigurationTest from IConfigurationTest
tests/conftest.py  # Share test fixtures and isolated clients
tests/constants/__init__.py  # Export IConstantTest
tests/constants/abstraction.py  # Define IConstantTest from ITest
tests/constants/api/__init__.py  # Export IAPIConstantTest
tests/constants/api/abstraction.py  # Define IAPIConstantTest from IConstantTest
tests/constants/api/definition/__init__.py  # Export IDefinitionConstantTest
tests/constants/api/definition/abstraction.py  # Define IDefinitionConstantTest from IAPIConstantTest
tests/constants/config/__init__.py  # Export IConfigConstantTest
tests/constants/config/abstraction.py  # Define IConfigConstantTest from IConstantTest
tests/constants/config/auth/__init__.py  # Export IAuthConstantTest
tests/constants/config/auth/abstraction.py  # Define IAuthConstantTest from IConfigConstantTest
tests/constants/config/database/__init__.py  # Export IDatabaseConstantTest
tests/constants/config/database/abstraction.py  # Define IDatabaseConstantTest from IConfigConstantTest
tests/constants/config/notification/__init__.py  # Export INotificationConstantTest
tests/constants/config/notification/abstraction.py  # Define INotificationConstantTest from IConfigConstantTest
tests/constants/db/__init__.py  # Export IDBConstantTest
tests/constants/db/abstraction.py  # Define IDBConstantTest from IConstantTest
tests/constants/encoding/__init__.py  # Export IEncodingConstantTest
tests/constants/encoding/abstraction.py  # Define IEncodingConstantTest from IConstantTest
tests/constants/exception/__init__.py  # Export IExceptionConstantTest
tests/constants/exception/abstraction.py  # Define IExceptionConstantTest from IConstantTest
tests/constants/http/__init__.py  # Export IHTTPConstantTest
tests/constants/http/abstraction.py  # Define IHTTPConstantTest from IConstantTest
tests/constants/layer/__init__.py  # Export ILayerConstantTest
tests/constants/layer/abstraction.py  # Define ILayerConstantTest from IConstantTest
tests/constants/lookup/__init__.py  # Export ILookupConstantTest
tests/constants/lookup/abstraction.py  # Define ILookupConstantTest from IConstantTest
tests/constants/middleware/__init__.py  # Export IMiddlewareConstantTest
tests/constants/middleware/abstraction.py  # Define IMiddlewareConstantTest from IConstantTest
tests/controllers/__init__.py  # Export IControllerTest
tests/controllers/abstraction.py  # Define IControllerTest from ITest
tests/controllers/api/__init__.py  # Export IAPIControllerTest
tests/controllers/api/abstraction.py  # Define IAPIControllerTest from IControllerTest
tests/controllers/api/v1/__init__.py  # Export IV1ControllerTest
tests/controllers/api/v1/abstraction.py  # Define IV1ControllerTest from IAPIControllerTest
tests/controllers/health/__init__.py  # Export IHealthControllerTest
tests/controllers/health/abstraction.py  # Define IHealthControllerTest from IControllerTest
tests/decorators/__init__.py  # Export IDecoratorTest
tests/decorators/abstraction.py  # Define IDecoratorTest from ITest
tests/dependencies/__init__.py  # Export IDependencyTest
tests/dependencies/abstraction.py  # Define IDependencyTest from ITest
tests/dtos/__init__.py  # Export IDTOTest
tests/dtos/abstraction.py  # Define IDTOTest from ITest
tests/dtos/agent/__init__.py  # Export IAgentDTOTest
tests/dtos/agent/abstraction.py  # Define IAgentDTOTest from IDTOTest
tests/dtos/configuration/__init__.py  # Export IConfigurationDTOTest
tests/dtos/configuration/abstraction.py  # Define IConfigurationDTOTest from IDTOTest
tests/dtos/configuration/auth/__init__.py  # Export IAuthConfigurationDTOTest
tests/dtos/configuration/auth/abstraction.py  # Define IAuthConfigurationDTOTest from IConfigurationDTOTest
tests/dtos/configuration/database/__init__.py  # Export IDatabaseConfigurationDTOTest
tests/dtos/configuration/database/abstraction.py  # Define IDatabaseConfigurationDTOTest from IConfigurationDTOTest
tests/dtos/configuration/notification/__init__.py  # Export INotificationConfigurationDTOTest
tests/dtos/configuration/notification/abstraction.py  # Define INotificationConfigurationDTOTest from IConfigurationDTOTest
tests/dtos/db/__init__.py  # Export IDBDTOTest
tests/dtos/db/abstraction.py  # Define IDBDTOTest from IDTOTest
tests/dtos/docstrings/__init__.py  # Export the documentation test interface
tests/dtos/docstrings/abstraction.py  # Inherit the shared DTO test interface
tests/dtos/docstrings/test_class.py  # Test class docstring validation and provider resolution
tests/dtos/docstrings/test_file.py  # Test file docstring validation and provider resolution
tests/dtos/docstrings/test_method.py  # Test method docstring validation and provider resolution
tests/dtos/docstrings/test_module.py  # Test module docstring validation and provider resolution
tests/dtos/middleware/__init__.py  # Export IMiddlewareDTOTest
tests/dtos/middleware/abstraction.py  # Define IMiddlewareDTOTest from IDTOTest
tests/dtos/middleware/payload/__init__.py  # Export IPayloadMiddlewareDTOTest
tests/dtos/middleware/payload/abstraction.py  # Define IPayloadMiddlewareDTOTest from IMiddlewareDTOTest
tests/dtos/middleware/rate_limit/__init__.py  # Export IRateLimitMiddlewareDTOTest
tests/dtos/middleware/rate_limit/abstraction.py  # Define IRateLimitMiddlewareDTOTest from IMiddlewareDTOTest
tests/dtos/middleware/whitelist/__init__.py  # Export IWhitelistMiddlewareDTOTest
tests/dtos/middleware/whitelist/abstraction.py  # Define IWhitelistMiddlewareDTOTest from IMiddlewareDTOTest
tests/dtos/request/__init__.py  # Export IRequestDTOTest
tests/dtos/request/abstraction.py  # Define IRequestDTOTest from IDTOTest
tests/dtos/response/__init__.py  # Export IResponseDTOTest
tests/dtos/response/abstraction.py  # Define IResponseDTOTest from IDTOTest
tests/dtos/response/document/__init__.py  # Export IDocumentResponseDTOTest
tests/dtos/response/document/abstraction.py  # Define IDocumentResponseDTOTest from IResponseDTOTest
tests/dtos/service/__init__.py  # Export IServiceDTOTest
tests/dtos/service/abstraction.py  # Define IServiceDTOTest from IDTOTest
tests/dtos/utility/__init__.py  # Export IUtilityDTOTest
tests/dtos/utility/abstraction.py  # Define IUtilityDTOTest from IDTOTest
tests/exceptions/__init__.py  # Export IExceptionTest
tests/exceptions/abstraction.py  # Define IExceptionTest from ITest
tests/exceptions/api/__init__.py  # Export IAPIExceptionTest
tests/exceptions/api/abstraction.py  # Define IAPIExceptionTest from IExceptionTest
tests/exceptions/api/bad_input/__init__.py  # Export IBadInputExceptionTest
tests/exceptions/api/bad_input/abstraction.py  # Define IBadInputExceptionTest from IAPIExceptionTest
tests/exceptions/api/not_found/__init__.py  # Export INotFoundExceptionTest
tests/exceptions/api/not_found/abstraction.py  # Define INotFoundExceptionTest from IAPIExceptionTest
tests/exceptions/api/security/__init__.py  # Export ISecurityExceptionTest
tests/exceptions/api/security/abstraction.py  # Define ISecurityExceptionTest from IAPIExceptionTest
tests/exceptions/app/__init__.py  # Export IAppExceptionTest
tests/exceptions/app/abstraction.py  # Define IAppExceptionTest from IExceptionTest
tests/exceptions/app/auth/__init__.py  # Export IAuthExceptionTest
tests/exceptions/app/auth/abstraction.py  # Define IAuthExceptionTest from IAppExceptionTest
tests/exceptions/app/configuration/__init__.py  # Export IConfigurationExceptionTest
tests/exceptions/app/configuration/abstraction.py  # Define IConfigurationExceptionTest from IAppExceptionTest
tests/exceptions/http/__init__.py  # Export IHTTPExceptionTest
tests/exceptions/http/abstraction.py  # Define IHTTPExceptionTest from IExceptionTest
tests/factories/__init__.py  # Export IFactoryTest
tests/factories/abstraction.py  # Define IFactoryTest from ITest
tests/middlewares/__init__.py  # Export IMiddlewareTest
tests/middlewares/abstraction.py  # Define IMiddlewareTest from ITest
tests/middlewares/auth/__init__.py  # Export IAuthMiddlewareTest
tests/middlewares/auth/abstraction.py  # Define IAuthMiddlewareTest from IMiddlewareTest
tests/middlewares/encryption/__init__.py  # Export IEncryptionMiddlewareTest
tests/middlewares/encryption/abstraction.py  # Define IEncryptionMiddlewareTest from IMiddlewareTest
tests/middlewares/request/__init__.py  # Export IRequestMiddlewareTest
tests/middlewares/request/abstraction.py  # Define IRequestMiddlewareTest from IMiddlewareTest
tests/middlewares/validation/__init__.py  # Export IValidationMiddlewareTest
tests/middlewares/validation/abstraction.py  # Define IValidationMiddlewareTest from IMiddlewareTest
tests/middlewares/websocket/__init__.py  # Export IWebSocketMiddlewareTest
tests/middlewares/websocket/abstraction.py  # Define IWebSocketMiddlewareTest from IMiddlewareTest
tests/models/__init__.py  # Export IModelTest
tests/models/abstraction.py  # Define IModelTest from ITest
tests/models/lookup/__init__.py  # Export ILookupModelTest
tests/models/lookup/abstraction.py  # Define ILookupModelTest from IModelTest
tests/orchestrator/__init__.py  # Export IOrchestratorTest
tests/orchestrator/abstraction.py  # Define IOrchestratorTest from ITest
tests/orchestrator/api/__init__.py  # Export IAPIOrchestratorTest
tests/orchestrator/api/abstraction.py  # Define IAPIOrchestratorTest from IOrchestratorTest
tests/orchestrator/api/v1/__init__.py  # Export IV1OrchestratorTest
tests/orchestrator/api/v1/abstraction.py  # Define IV1OrchestratorTest from IAPIOrchestratorTest
tests/repositories/__init__.py  # Export IRepositoryTest
tests/repositories/abstraction.py  # Define IRepositoryTest from ITest
tests/repositories/lookup/__init__.py  # Export ILookupRepositoryTest
tests/repositories/lookup/abstraction.py  # Define ILookupRepositoryTest from IRepositoryTest
tests/scripts/__init__.py  # Export the command test interface
tests/scripts/abstraction.py  # Share the command test interface
tests/scripts/test_check_docstrings.py  # Test missing files, methods, classes and stale argument lists
tests/services/__init__.py  # Export IServiceTest
tests/services/abstraction.py  # Define IServiceTest from ITest
tests/services/repository/__init__.py  # Export IRepositoryServiceTest
tests/services/repository/abstraction.py  # Define IRepositoryServiceTest from IServiceTest
tests/test_backup.py  # Test backup
tests/test_check_quotas.py  # Test check quotas
tests/test_config_store.py  # Test config store
tests/test_database.py  # Test database
tests/test_database_integration.py  # Test database integration
tests/test_dependencies.py  # Test dependencies
tests/test_deployment.py  # Test deployment
tests/test_device_hmac.py  # Test device hmac
tests/test_http_concurrency.py  # Test HTTP admission and connection reuse
tests/test_import_order.py  # Test import order
tests/test_layer_inheritance.py  # Test layer inheritance
tests/test_layer_providers.py  # Test layer providers
tests/test_logging_middleware.py  # Test logging middleware
tests/test_mcp.py  # Test mcp
tests/test_mcp_definition.py  # Test mcp definition
tests/test_monitoring.py  # Test monitoring
tests/test_postgres_target.py  # Test postgres target
tests/test_pre_context.py  # Test pre context
tests/test_providers.py  # Test providers
tests/test_providers_aws.py  # Test providers aws
tests/test_prune_logs.py  # Test prune logs
tests/test_rate_limit.py  # Test rate limit
tests/test_reconcile_uploads.py  # Test reconcile uploads
tests/test_redis.py  # Test redis
tests/test_redis_integration.py  # Test redis integration
tests/test_release.py  # Test release
tests/test_release_integration.py  # Test release integration
tests/test_request_boundaries.py  # Test request boundaries
tests/test_request_context.py  # Test request context
tests/test_runtime.py  # Test runtime
tests/test_signed_context.py  # Test signed context
tests/test_storage_binding.py  # Test storage binding
tests/test_upload.py  # Test upload
tests/test_upload_failures.py  # Test upload failures
tests/test_upload_integration.py  # Test upload integration
tests/utilities/__init__.py  # Export IUtilityTest
tests/utilities/abstraction.py  # Define IUtilityTest from ITest
tests/utilities/database/__init__.py  # Export IDatabaseUtilityTest
tests/utilities/database/abstraction.py  # Define IDatabaseUtilityTest from IUtilityTest
tests/utilities/email/__init__.py  # Export IEmailUtilityTest
tests/utilities/email/abstraction.py  # Define IEmailUtilityTest from IUtilityTest
tests/utilities/llm/__init__.py  # Export ILLMUtilityTest
tests/utilities/llm/abstraction.py  # Define ILLMUtilityTest from IUtilityTest
tests/utilities/messaging/__init__.py  # Export IMessagingUtilityTest
tests/utilities/messaging/abstraction.py  # Define IMessagingUtilityTest from IUtilityTest
tests/utilities/otp/__init__.py  # Export IOTPUtilityTest
tests/utilities/otp/abstraction.py  # Define IOTPUtilityTest from IUtilityTest
tests/utilities/payments/__init__.py  # Export IPaymentsUtilityTest
tests/utilities/payments/abstraction.py  # Define IPaymentsUtilityTest from IUtilityTest
tests/utilities/queue/__init__.py  # Export IQueueUtilityTest
tests/utilities/queue/abstraction.py  # Define IQueueUtilityTest from IUtilityTest
tests/utilities/request/__init__.py  # Export IRequestUtilityTest
tests/utilities/request/abstraction.py  # Define IRequestUtilityTest from IUtilityTest
tests/utilities/storage/__init__.py  # Export IStorageUtilityTest
tests/utilities/storage/abstraction.py  # Define IStorageUtilityTest from IUtilityTest
```

</details>

<details>
<summary>utilities (132)</summary>

```text
utilities/__init__.py  # Export IUtility
utilities/abstraction.py  # Define IUtility from UtilityLayer
utilities/agent_tool.py  # Implement AgentToolUtility
utilities/blocking_io.py  # Provide run_blocking
utilities/bytes.py  # Implement BytesUtility
utilities/cache/__init__.py  # Export ICacheUtility
utilities/cache/abstraction.py  # Define ICacheUtility from IUtility
utilities/cache/redis.py  # Implement RedisUtility
utilities/compression/__init__.py  # Export ICompressionUtility
utilities/compression/abstraction.py  # Define ICompressionUtility from IUtility
utilities/compression/brotli.py  # Implement BrotliUtility
utilities/compression/gzip.py  # Implement GzipUtility
utilities/compression/payload.py  # Implement PayloadCompressionUtility
utilities/crypto/__init__.py  # Export ICryptoUtility
utilities/crypto/abstraction.py  # Define ICryptoUtility from IUtility
utilities/crypto/crypto.py  # Implement CryptoUtility
utilities/crypto/ecdh.py  # Implement ECDHUtility
utilities/crypto/fernet.py  # Implement FernetCryptoUtility
utilities/database/__init__.py  # Export IDatabaseUtility
utilities/database/abstraction.py  # Define IDatabaseUtility from IUtility
utilities/database/mongo.py  # Implement MongoDatabaseUtility
utilities/database/postgres.py  # Implement _Timeouts, PostgresDatabaseUtility
utilities/database/target.py  # Implement PostgresTarget
utilities/document/__init__.py  # Export IDocumentUtility
utilities/document/abstraction.py  # Define IDocumentUtility from IUtility
utilities/document/claims.py  # Implement UploadClaims
utilities/document/image.py  # Provide validated_image, verify_image_format, to_png
utilities/document/scanner.py  # Implement ScanUnavailable, DocumentScanner
utilities/document/uploads.py  # Provide safe_document_filename, read_document_bytes, verify_document_type
utilities/email/__init__.py  # Export IEmailUtility
utilities/email/abstraction.py  # Define IEmailUtility from IUtility
utilities/email/sendgrid.py  # Implement SendGridEmailUtility
utilities/email/smtp.py  # Implement SMTPEmailUtility
utilities/email/verification.py  # Provide disposable_email_domains, normalized_domain, email_domain and others
utilities/env.py  # Implement EnvUtility
utilities/faker.py  # Implement FakerUtility
utilities/feature.py  # Implement FeatureUtility
utilities/hmac.py  # Implement DeviceHMAC
utilities/llm/__init__.py  # Export ILLMUtility
utilities/llm/abstraction.py  # Define ILLMUtility from IUtility
utilities/llm/claude.py  # Implement ClaudeLLMUtility
utilities/llm/deepseek.py  # Implement DeepSeekLLMUtility
utilities/llm/fallback.py  # Implement FallbackLLMUtility
utilities/llm/gemini.py  # Implement GeminiLLMUtility
utilities/llm/glm.py  # Implement GLMLLMUtility
utilities/llm/grok.py  # Implement GrokLLMUtility
utilities/llm/herogpu.py  # Implement HeroGPULLMUtility
utilities/llm/kimi.py  # Implement KimiLLMUtility
utilities/llm/minimax.py  # Implement MiniMaxLLMUtility
utilities/llm/nvidia.py  # Implement NvidiaLLMUtility
utilities/llm/openai.py  # Implement OpenAILLMUtility, AzureOpenAILLMUtility
utilities/llm/openrouter.py  # Implement OpenRouterLLMUtility
utilities/llm/vercel.py  # Implement VercelGatewayLLMUtility
utilities/llm/xiaomi.py  # Implement XiaomiLLMUtility
utilities/log_identity.py  # Provide log_identity
utilities/messaging/__init__.py  # Export IMessagingUtility
utilities/messaging/abstraction.py  # Define IMessagingUtility from IUtility
utilities/messaging/slack.py  # Implement SlackMessagingUtility
utilities/messaging/sms.py  # Implement SMSUtility
utilities/messaging/teams.py  # Implement TeamsMessagingUtility
utilities/messaging/telegram.py  # Implement TelegramMessagingUtility
utilities/messaging/whatsapp.py  # Implement WhatsAppMessagingUtility
utilities/metrics.py  # Provide increment, observe, exposition
utilities/otp/__init__.py  # Export IOTPUtility
utilities/otp/abstraction.py  # Define IOTPUtility from IUtility
utilities/otp/alphabetic.py  # Implement AlphabeticOTPUtility
utilities/otp/alphanumeric.py  # Implement AlphanumericOTPUtility
utilities/otp/digit.py  # Implement DigitOTPUtility
utilities/otp/hex.py  # Implement HexOTPUtility
utilities/otp/passphrase.py  # Implement PassphraseOTPUtility
utilities/payments/__init__.py  # Export IPaymentGatewayUtility
utilities/payments/abstraction.py  # Define IPaymentGatewayUtility from IUtility
utilities/payments/razorpay.py  # Implement RazorpayGatewayUtility
utilities/payments/stripe.py  # Implement StripeGatewayUtility
utilities/performance/__init__.py  # Export IPerformanceUtility
utilities/performance/abstraction.py  # Define IPerformanceUtility from IUtility
utilities/performance/access_cache.py  # Implement AccessCacheUtility
utilities/performance/batch_loader.py  # Implement BatchLoaderUtility
utilities/performance/slow_call.py  # Implement SlowCallUtility
utilities/pydantic/__init__.py  # Export IField, IDateField, IDField
utilities/pydantic/abstraction.py  # Define IField from IUtility
utilities/pydantic/boolean.py  # Implement BooleanField, StringBooleanField
utilities/pydantic/date.py  # Implement IDateField, DateField
utilities/pydantic/date_time.py  # Implement DateTimeField, CreatedAtField, ExpiresAtField
utilities/pydantic/decimal.py  # Implement DecimalField, MoneyField, PercentageField
utilities/pydantic/dict.py  # Implement DictField, JSONField
utilities/pydantic/dto.py  # Implement DTOField
utilities/pydantic/enum.py  # Implement EnumField
utilities/pydantic/file.py  # Implement FileField
utilities/pydantic/float.py  # Implement FloatField
utilities/pydantic/identifier.py  # Implement IdentifierField, URNField, ULIDField
utilities/pydantic/integer.py  # Implement IntegerField, IDField, CountField and others
utilities/pydantic/list.py  # Implement ListField
utilities/pydantic/string.py  # Implement StringField, TextField, DescriptionField and others
utilities/pydantic/webhook.py  # Implement WebhookField, StripeWebhookField
utilities/queue/__init__.py  # Export IQueueUtility
utilities/queue/abstraction.py  # Define IQueueUtility from IUtility
utilities/queue/sqs.py  # Implement QueueError, QueueConfigurationError, SendReceipt and others
utilities/request/__init__.py  # Export IRequestUtility
utilities/request/abstraction.py  # Define IRequestUtility from IUtility
utilities/request/client.py  # Provide route_path, trusted_proxies, client_ip and others
utilities/request/context.py  # Provide set_request_context, get_request_context, clear_request_context
utilities/request/disposition.py  # Implement ContentDispositionUtility
utilities/request/response.py  # Provide error_response, handle_http_error, handle_validation_error and others
utilities/security/__init__.py  # Export ISecurityUtility
utilities/security/abstraction.py  # Define ISecurityUtility from IUtility
utilities/security/attempt_guard.py  # Implement AttemptGuardUtility
utilities/security/blacklist.py  # Implement BlacklistUtility
utilities/security/canonical_text.py  # Implement CanonicalTextUtility
utilities/security/external_identity.py  # Implement ExternalIdentityUtility
utilities/security/graphql_limit.py  # Implement GraphQLLimitUtility
utilities/security/hashing.py  # Implement HashingUtility
utilities/security/hmac.py  # Implement HMACUtility
utilities/security/jwt.py  # Implement JWTUtility
utilities/security/key.py  # Implement KeyUtility
utilities/security/master_key.py  # Implement MasterKeyUtility
utilities/security/request_framing.py  # Implement RequestFramingUtility
utilities/security/safe_object.py  # Implement SafeObjectUtility
utilities/security/safe_pattern.py  # Implement SafePatternUtility
utilities/security/safe_template.py  # Implement SafeTemplateUtility
utilities/security/safe_xml.py  # Implement SafeXMLUtility
utilities/security/saml_assertion.py  # Implement SamlAssertionUtility
utilities/simulation/__init__.py  # Export ISimulationUtility
utilities/simulation/abstraction.py  # Define ISimulationUtility from IUtility
utilities/simulation/client.py  # Implement SimulationClient
utilities/storage/__init__.py  # Export IStorageUtility
utilities/storage/abstraction.py  # Define IStorageUtility from IUtility
utilities/storage/s3.py  # Implement StorageListingError, S3StorageUtility
utilities/urn.py  # Implement URNUtility
utilities/validation.py  # Implement ValidationUtility
utilities/webhook.py  # Implement WebhookUtility
utilities/websocket.py  # Provide refuse_websocket

```

</details>
