## ADDED Requirements

### Requirement: Client address behind proxies
The service SHALL treat repeated `X-Forwarded-For` lines as one ordered list and trust only hops appended by configured proxies.

#### Scenario: Forged header line
- **WHEN** a client sends its own `X-Forwarded-For` line and a trusted proxy appends another
- **THEN** request policy uses the address supplied by the proxy
