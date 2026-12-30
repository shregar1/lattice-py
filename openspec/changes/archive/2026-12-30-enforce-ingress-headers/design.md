## Decisions
Keep forwarded protocol trust disabled. Let the proxy set a single HSTS header even for errors. Require the configured one-year policy on HTTPS probes and no-store for every authenticated identity response. Preserve local HTTP probes. Use the existing failure path for deployment checks.

## Risks
Existing proxies must provide the policy before rollout. Confirm every subordinate host supports HTTPS before enabling includeSubDomains.
