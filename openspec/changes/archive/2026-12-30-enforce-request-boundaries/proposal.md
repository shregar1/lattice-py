## Why
Remove database access and HTTP response construction from the wrong layers.

## What Changes
Keep persistence behind repositories, use services from middleware, and return data to controllers for response handling. Apply @api and @timer to controller handlers. Validate the enabled operations and document MCP and agent access.

## Capabilities

### Modified Capabilities
- `runtime-lifecycle` covers request flow and persistence.

## Impact

Internal imports and wiring change while HTTP contracts stay stable.
