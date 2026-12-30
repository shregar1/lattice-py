## ADDED Requirements

### Requirement: URN-based request logging
Lattice SHALL omit fields ending in _id from shared request logging and preserve the authenticated tenant claim.

#### Scenario: Distinct tenant and user
- **WHEN** a signed request authenticates with a distinct tenant
- **THEN** log urn, reference_urn, user_urn, tenant_urn and user_type_code without substituting the user for the tenant
