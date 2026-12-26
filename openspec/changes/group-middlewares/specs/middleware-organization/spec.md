## ADDED Requirements

### Requirement: HTTP middleware groups
Lattice SHALL group middleware by responsibility while preserving top-level exports and factory mappings.

#### Scenario: Import HTTP layers
- **WHEN** a caller selects a package by responsibility
- **THEN** access exports agent access, blacklist, whitelist and rate limiting
- **AND** request exports context, path, payload size and upload concurrency
- **AND** response exports cache, compression and security headers

#### Scenario: Build the application
- **WHEN** the application registers middleware
- **THEN** the same layers run in the same order
