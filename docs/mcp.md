# Read document metadata through MCP

The optional `document_metadata` tool returns the name, media type, size, upload time and UUID of one document. The API checks the administrator's identity, owner and tenant. The agent cannot upload documents or fetch file contents. Leave `LATTICE_DOCUMENT_READ` unset to keep the read route and tool disabled.

## Configure both services

Install the `mcp` extra on the MCP worker. Run `lattice-agent-key` twice in a private terminal. Keep the two raw keys in the MCP worker's secret store. Give both services the same hashes and permissions.

Set `LATTICE_CONFIG_DIR` to the directory containing `auth/agent/config.json`, for example `/etc/lattice`. Create that JSON file with the following structure.

```json
{
  "mcp_key_hash": "<server key hash>",
  "agents": {
    "DOCUMENT_READER": {
      "key_hash": "<agent key hash>",
      "access": {"read": true, "write": false, "delete": false},
      "tags": ["DOCUMENT"]
    }
  }
}
```

If `MONGO_URL` is set, configuration is read from MongoDB. Use `python -m scripts.import_configs` to import the external directory into the selected database. Restart both services after changing credentials or permissions.

Enable `LATTICE_DOCUMENT_READ=true` on both the API and MCP worker. The API serves `GET /api/v1/admin/document/{urn}` for authorized administrators. The MCP worker also requires the following environment settings.

```dotenv
MCP_AGENT=DOCUMENT_READER
MCP_AGENT_KEY=<raw agent key>
MCP_KEY=<raw server key>
MCP_PUBLIC_URL=https://mcp.example.org
MCP_BACKEND_URL=https://api.example.org
MCP_LOGIN_URL=https://identity.example.org/sign-in
```

## Connect an identity service

The operator supplies the login endpoint. Use a trusted HTTPS URL. For an endpoint on the API host, replace `MCP_LOGIN_URL` with `MCP_LOGIN_PATH=/sign-in`. HTTP is allowed only on loopback. Redirects are rejected.

The MCP worker posts JSON with `email`, `password` and `agent` to the login endpoint. Service keys and API bearer tokens stay out of that request. The identity service must verify the credentials and authorize the requested agent. A successful HTTP 200 response must contain a JSON grant like this one.

```json
{
  "status": "SUCCESS",
  "data": {
    "access_token": "<short-lived API token>",
    "user_urn": "<document owner>",
    "user_type": "ADMIN",
    "expires_at": 1900000000
  }
}
```

Use the actual expiry in Unix seconds. The API token must pass the API's JWT checks and carry the same `sub` as `user_urn`, `user_type_code=ADMIN`, `agent=DOCUMENT_READER`, and the appropriate `tenant_urn` when applicable. Login refusals may use HTTP 401 or 403. Keep passwords, tokens and sign-in query strings out of access logs.

## Deploy as a service

The release bundle carries a second locked requirement set for the worker, `requirements-mcp.txt`, covered by the same manifest digest as the API's. On the worker host:

1. Create the unprivileged `lattice-mcp` user and `/srv/lattice-mcp`, writable by the release operator and read-only to the service user. Install [lattice-mcp.service](../deploy/lattice-mcp.service) under `/etc/systemd/system`, reload systemd and enable it.
2. Put the settings above in `/etc/lattice/mcp.env`, readable only by root and the release operator. Add `LATTICE_CONFIG_DIR` and exactly one unquoted line `LATTICE_STAGE=staging` or `LATTICE_STAGE=production`. The deployment refuses a stage that differs from this file.
3. Deploy with `python3 deploy/release.py mcp /path/to/bundle --digest DIGEST --stage staging`, or choose `mcp-staging` or `mcp-production` in the [release workflow](../.github/workflows/release.yml) with self-hosted runners labeled `lattice-mcp-staging` and `lattice-mcp-production`. It verifies the bundle, installs it with hash-checked dependencies, switches `/srv/lattice-mcp/current`, restarts the unit and waits up to a minute for `GET /health` on `MCP_HOST` and `MCP_PORT`.
4. A failed restart or health check restores the previous installation. To go back later, run `python3 deploy/release.py rollback-mcp --stage staging` on the host.

The health check confirms the worker is listening. It does not identify the running bundle, so confirm `/srv/lattice-mcp/current` after a deployment. Deploy the API first when a release changes the metadata route.

## Run and verify

Run `python -m mcp_server`. The default bind address is `127.0.0.1` on port `8100`. Adjust `MCP_HOST` and `MCP_PORT` as needed. Forward the public host through the TLS proxy and connect the MCP client to `https://mcp.example.org/mcp`. After sign-in, list tools and call `document_metadata` with an existing document UUID in `urn`. Verify that another account's document is unavailable.

The command runs a single worker with in-memory pending codes. For multiple workers, construct `MCPServer(setting, ExternalLoginBackend(setting, login_url), document_read=True, code_redis=client).build()` with shared settings and an async Redis client supporting `GETDEL`. The caller closes the Redis client.
