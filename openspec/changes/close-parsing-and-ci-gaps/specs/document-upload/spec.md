## ADDED Requirements

### Requirement: Refuse malformed Word archives
The API SHALL accept only stored or deflated entries in Word archives and return a structured 400 response for damaged archives. It MUST verify every entry and bound memory by the declared sizes. It MUST refuse entries that share stored data.

#### Scenario: Damaged or unsupported archive
- **WHEN** any entry in an archive has corrupt data, an invalid entry offset or an unsupported compression method
- **THEN** the response is 400 and nothing is stored

#### Scenario: Understated entry size
- **WHEN** an entry expands far beyond its declared size
- **THEN** validation does not expand the remainder into memory
