## Why
Exceptions, constants, dependencies and models lack inherited request logging.

## What Changes
Use ILayer for all ten named layers and retain each existing interface.

## Capabilities
### Modified Capabilities
- runtime-lifecycle

## Impact
Internal class hierarchy and shared logging only.
The app.Application class replaces application.create_app across main, release verification, simulation, packaging and Python callers.

Document mandatory request boundaries and package conventions. Export nested interfaces, check import order and verify the application entry point.
