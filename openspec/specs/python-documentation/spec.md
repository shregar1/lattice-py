# python-documentation Specification

## Purpose

Give maintainers a consistent way to discover package contents and Python interfaces. Detect stale docstring inventories and malformed sections during local checks before changes reach reviewers.

## Requirements

### Requirement: Document Python interfaces
Every repository Python source SHALL follow the package or file template and document each class and callable according to docs/rules.md.
#### Scenario: Review source documentation
- **WHEN** checking Python sources including tests
- **THEN** each initializer lists sibling files, other modules identify their public symbols, classes describe attributes and methods, and functions describe arguments, results and failures

### Requirement: Validate docstrings through dedicated DTOs
The documentation check SHALL resolve separate module, file, class and method DTOs via the DTO dependency and factory, accept raw and cleaned Python docstrings, and return a failure status on a format violation.
#### Scenario: A public interface changes
- **WHEN** a source file adds an undocumented public function or changes its callable parameters
- **THEN** make check-docstrings reports the stale inventory or argument list with the source location
#### Scenario: A section is missing or repeated
- **WHEN** input differs from the ordered headings for the selected DTO
- **THEN** validation rejects the input
