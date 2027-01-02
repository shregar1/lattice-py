## ADDED Requirements

### Requirement: Complete CI verification
CI SHALL run the documentation check and adversarial uploads and audit the locked Linux dependencies of each tested Python version, including optional ones.

#### Scenario: Known vulnerability without a fix
- **WHEN** an advisory has no fixed release and the affected code is not used
- **THEN** the audit names that advisory as an explicit exception and still fails on any other
