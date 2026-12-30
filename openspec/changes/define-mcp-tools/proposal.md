## Why
MCP tool metadata lives inside transport code and has no typed definition.

## What Changes
Build MCPDTO entries through MCPDefinition from permitted APIs.

## Capabilities
### New Capabilities
- `mcp-tools` defines typed MCP tool metadata.
### Modified Capabilities
None.

## Impact
The MCP catalog consumes these definitions. API access checks and backend calls stay unchanged.
