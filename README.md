# Personal Finance MCP Server

This server uses authenticated Streamable HTTP. It does not expose STDIO.

## Start the server

Set a long random bearer token, then run the service:

```sh
export MCP_AUTH_TOKEN="paste-a-long-random-token-here"
uv run python main.py
```

By default it listens on `0.0.0.0:8000`, with the MCP endpoint at `/mcp`.
Use `MCP_HOST` and `MCP_PORT` to change the bind address and port. The database
defaults to `expenses.db` in this project directory; set
`EXPENSE_TRACKER_DB_PATH` to a persistent mounted location on a host.

## Connect MCP Inspector

In another terminal, launch Inspector:

```sh
npx -y @modelcontextprotocol/inspector
```

In Inspector, choose **Streamable HTTP**, enter `http://127.0.0.1:8000/mcp`
for a local connectivity check, and set the bearer token to the same value as
`MCP_AUTH_TOKEN`. For a hosted server, use its HTTPS URL, such as
`https://your-host.example/mcp`.

For internet access, deploy the process on a host that supports persistent
storage and terminate TLS at the host or a reverse proxy. Do not expose plain
HTTP publicly. The SQLite database is for one server instance; use a shared
database and per-user authorization before scaling to multiple users or
replicas.
