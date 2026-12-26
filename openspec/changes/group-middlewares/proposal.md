## Why
Lattice groups access and response handling with request processing, making shared layers harder to find across Lattice and Meridian.

## What Changes
Move seven modules into access and response packages. Update imports and test patch targets.

## Capabilities
### New Capabilities
- `middleware-organization` groups HTTP layers by responsibility.
### Modified Capabilities
None.

## Impact
Direct module imports change. Top-level exports and middleware execution remain stable.
