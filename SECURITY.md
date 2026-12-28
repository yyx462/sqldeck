# Security Policy

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Instead, use **GitHub Private Vulnerability Reporting** under the **Security** tab of this repository (*Security -> Advisories -> Report a vulnerability*).

Include:
- Steps to reproduce or a minimal proof of concept
- Affected `sqldeck --version` and OS
- Potential impact (e.g., credential disclosure, command injection, read-only bypass)

We aim to acknowledge reports within 72 hours and coordinate a fix before public disclosure.

## Credential & Query Security Model

`sqldeck` is designed so database credentials never appear in SQL buffers, saved tabs, query history, clipboard copies, or AI copilot prompts:

1. **Connections file (`~/.config/sqldeck/connections.ini`):**
   - `sqldeck --init` creates the file with mode `0600`.
   - `sqldeck` warns on startup if the active connections file has group/world permissions (`mode != 600/400`).
   - Prefer `password = env:ENV_VAR_NAME` so passwords are read from environment variables rather than stored on disk.
2. **In-memory cross-connection macro expansion (`@conn.db.table` / `mysql(@conn, ...)` / `remote(@conn, ...)`):**
   - Credentials are injected strictly inside the HTTP execution boundary ([remote.blood](remote.blood)) and never written back to editor buffers, tabs, or `history.jsonl`.
   - `Connection`, `RemoteTarget`, and `ExpandedSql` omit `std.Show` so secrets cannot leak through debug formatting.
   - ClickHouse error messages and `EXPLAIN` output are scrubbed via `redact_remote_secrets` before display or AI forwarding.
   - Server-side audit note: ClickHouse masks table-function password arguments in `system.query_log`, but always follow least-privilege (read-only DB users) for remote accounts.
3. **AI Copilot (ACP):**
   - Only safe metadata (`@<name>`, engine kind, optional default DB name) is included in AI prompts—never hosts, ports, usernames, or passwords.
   - ACP tool permission requests default to read-only allow / write reject.
4. **Read-only mode (`RO`):**
   - For standard ClickHouse queries, `sqldeck` sends `&readonly=1` to ClickHouse.
   - ClickHouse rejects external table functions (`mysql()`, `remote()`, `postgresql()`) when `&readonly=1` is set; when a query uses remote macros in `RO` mode, `sqldeck` enforces single-statement read-only validation (`is_readonly_sql`) client-side and omits `&readonly=1`. Always enforce real access control on your database user roles as the primary boundary.
5. **Capability manifest (`package.blood`):**
   - Blood enforces explicit OS capability grants (`Fs`, `Net`, `Env`, `Process`) per dependency at compile time.
