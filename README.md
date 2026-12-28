# sqldeck

**A Vim-native terminal SQL IDE — DataGrip / DBeaver ergonomics in a single native binary, written 100% in [Blood](https://github.com/anomalyco/blood).**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Built in Blood](https://img.shields.io/badge/Built%20in-Blood%20v0.0.24-crimson.svg)](https://github.com/anomalyco/blood)

`sqldeck` brings a full multi-pane SQL workbench to your terminal: schema browser, Vim modal editor with schema-aware autocomplete, type-aligned results grid with visual selection stats and Array/JSON drill-down, **zero-credential cross-database joins**, and a vendor-agnostic **ACP (Agent Client Protocol)** AI copilot sidebar.

> **Engine status:** ClickHouse-first primary engine today (HTTP & HTTPS / ClickHouse Cloud), with federated cross-connection querying into **MySQL**, **ClickHouse**, and **PostgreSQL** via `@remote` macros.

---

## Why sqldeck?

- **Vim-first, DataGrip-class workflow:** Modal NORMAL/INSERT editing (`hjkl`, `w/b`, `dd`, `u`/`Ctrl+R`, `gt`/`gT` tabs), `<Space>` Neovim-style leader menu, cell-level results grid with `v`/`V` live selection stats (`n`, `uniq`, `sum`, `avg`, `min`, `max`), Table Cards (columns + keys + sample rows), and `EXPLAIN indexes = 1`.
- **Zero-credential cross-connection SQL (`@conn.db.table`):** Join ClickHouse analytics with MySQL user tables or another ClickHouse cluster without ever pasting passwords into SQL, history, tabs, or AI prompts:
  ```sql
  SELECT e.user_id, u.email, count() AS events
  FROM analytics.events AS e
  LEFT JOIN @mysql-app.app.users AS u ON e.user_id = u.id
  LEFT JOIN @ch-warehouse.default.profiles AS p ON e.user_id = p.user_id
  GROUP BY e.user_id, u.email
  LIMIT 50
  ```
  `sqldeck` expands `@conn.db.table` (and `mysql(@conn, ...)` / `remote(@conn, ...)` / `postgresql(@conn, ...)`) in memory at execution time using your local `connections.ini`, and scrubs passwords from any database error or `EXPLAIN` output.
- **Vendor-agnostic ACP AI Copilot (`Space a m` / `Space a e`):** Connects to any stdio [Agent Client Protocol (ACP)](https://agentclientprotocol.com) agent (default: `opencode acp`, configurable via `config.ini` or `SQLDECK_ACP_CMD`). Dynamically discovers available models and effort/thought levels directly from ACP `configOptions`—zero hardcoded vendor lock-in.
- **Instant startup, zero runtime dependencies:** Compiles to one native binary with a keep-alive HTTP/TLS reactor, 3 parallel workers (DB / AI / Utility), and cross-platform clipboard (`pbcopy` / `wl-copy` / `xclip` / `xsel` / OSC 52 over SSH).

---

## Built in Blood

`sqldeck` is written 100% in **[Blood](https://github.com/anomalyco/blood)** (`v0.0.24`), a new native systems/application language with:

- **Compile-time capability manifests (`package.blood`):** Every OS permission (`Fs`, `Net`, `Env`, `Process`, `Clock`) is explicitly declared and granted per dependency.
- **Algebraic effects & typed failures:** Functions declare exact side effects and failure modes (`needs { http.Client } fails { DbError }`), enforced by `blood check` and `blood lint`.
- **Declarative terminal UI + headless testing:** The entire 3-pane TUI and all 9 modals render via Blood's `tui.View` and are verified headlessly in milliseconds with `tui.TestApp` (`blood test`).

---

## Quick Start

### Option 1: Prebuilt Binary (Fastest)

Download the latest archive for macOS (`arm64`) or Linux (`x86_64`) from [GitHub Releases](https://github.com/yyx462/sqldeck/releases), extract `sqldeck` onto your `PATH`, and initialize config:

```sh
sqldeck --init
# Edit ~/.config/sqldeck/connections.ini (created with chmod 600)
sqldeck
```

### Option 2: Build from Source with Blood (`v0.0.24`)

Install [Blood v0.0.24](https://github.com/anomalyco/blood/releases/tag/v0.0.24), then:

```sh
git clone https://github.com/yyx462/sqldeck.git
cd sqldeck
./scripts/build.sh       # blood check + blood lint + blood test + build + install ~/.local/bin/sqldeck
sqldeck --init
sqldeck
```

### Option 3: 60-Second Local Sandbox (ClickHouse + MySQL)

```sh
docker compose -f docker-compose.demo.yml up -d
sqldeck --init
sqldeck --conn local --query "SELECT version()"
```

---

## Configuration

`sqldeck` cleanly separates **connections** (`connections.ini`) from **personal preferences** (`config.ini`) so you never need to fork the repo for custom setups:

| File | Env Override | Purpose |
|---|---|---|
| `~/.config/sqldeck/connections.ini` | `SQLDECK_CONNECTIONS` | Primary HTTP(S) connections & cross-DB `@remote` targets (`chmod 600`) |
| `~/.config/sqldeck/config.ini` | `SQLDECK_CONFIG` | ACP agent command, optional quick presets, custom connections path, optional tunnel CLI hook |
| `~/.local/state/sqldeck/` | `SQLDECK_STATE_DIR` | Autosaved SQL tabs, query history, recent `conn/db` MRU, and saved AI model/effort prefs |

### Connections (`connections.ini`)

Supports HTTP, HTTPS/TLS (ClickHouse Cloud), `env:VAR_NAME` password indirection, and cross-connection MySQL / ClickHouse / PostgreSQL remotes. See [connections.example.ini](connections.example.ini).

```ini
[cloud-https]
type = clickhouse-https
host = your-instance.clickhouse.cloud
port = 8443
user = default
password = env:CLICKHOUSE_CLOUD_PASSWORD
database = default

[mysql-app]
type = mysql
remote_host = 10.0.0.20
remote_port = 3306
user = readonly
password = env:MYSQL_READONLY_PASSWORD
```

### App Preferences (`config.ini`)

See [config.example.ini](config.example.ini). Configure any ACP agent, point to an existing INI file, or define optional local model presets (`Space a r`) and tunnel hooks without touching source code:

```ini
[ai]
acp_command = opencode acp
# Optional quick presets cycled with `Space a r`:
# presets = fast=provider/fast-model:low, deep=provider/pro-model:high
```

---

## CLI Usage

```sh
sqldeck                                            # launch TUI
sqldeck --init                                     # create starter config (0600)
sqldeck --list                                     # list primary connections
sqldeck --remotes                                  # list @remote targets (zero secrets)
sqldeck --conn local --query "SELECT version()"    # headless query (supports @conn.db.table)
sqldeck --version
```

---

## Keymap

- **Editor `[e]` & AI Prompt `[aa]`** (Vim NORMAL / INSERT; `Esc` stays in pane):
  - NORMAL: `i/a/o/O/I/A`, `h/j/k/l`, `w/W/e/E/b/B/ge`, `0/^/$`, `gg/G`, `f/F/t/T/;/,`, `%`, `d/c/y` + motions & text objects (`dw`/`de`/`cw`/`ciw`/`ci'`/`di(`/`dd`/`yy`), `D/C/S/s/x/X/r/J`, `p/P`, `u`/`Ctrl+R`, `gt`/`gT` tabs
  - INSERT: `Tab` schema + `@remote` autocomplete, `F5` / `Ctrl+Enter` run, `Ctrl+C` cancel running query
- **Results `[r]`** (Vim cell grid):
  - `h/j/k/l`, `0/^/$`, `gg/G`, `PgUp/PgDn` navigate cells (right-aligned numbers, dimmed `NULL`, tinted `Array`/`Map`)
  - `Enter` / `K` Cell Preview (pretty JSON/Array/Map, `h/l` prev/next col, `y` raw, `Y` pretty)
  - `a` Array Drill-down (`y` copy item, `J` generates `ARRAY JOIN` SQL)
  - `w`/`W` expand col(s), `e`/`E` expand/collapse row inline, `/` filter rows
  - `y` copy cell, `yy` copy row TSV, `v`/`V` visual select with live stats + `y` copy range
- **Schema `[dd]`:** `/` filter tables, `b` DB picker, `i` Table Card (columns + keys + 5 sample rows), `Enter` preview query
- **Leader `<Space>`:**
  - `Space d`: `d` focus · `t` toggle · `b` DB picker · `i` Table Card · `/` grep tables
  - `Space a`: `a` prompt · `o` output · `t` toggle · `m` **ACP Model picker** · `e` **ACP Effort picker** · `r` local presets · `p` apply SQL · `s` ask about selection · `v` EXPLAIN AI SQL · `n` new
  - `Space q`: `r` run · `e` `EXPLAIN indexes = 1` · `c` clear · `w` RO/RW toggle · `l` toggle editor auto-wrap / no-wrap
  - `Space c`: `r` (or `Space @`) **Remotes picker** (`Enter` insert `@conn.`, `Tab` discover remote tables) · `h` (or `Space o`) recent `conn/db` picker · `1..9` switch connection
  - `Space b`: `n` new autosaved tab · `x` close · `1..9` switch
  - `Space y`: `c` cell · `r` row · `t` TSV · `f` export CSV · `a` AI · `s` SQL
  - `Space h` history · `Space z` zoom pane · `Space w h/j/k/l` resize · `Space t` theme · `Space ?` help · `Ctrl+Q` quit

---

## Architecture

| File | Role |
|---|---|
| `package.blood` | Blood package manifest + explicit OS capability grants |
| `config.blood` | `connections.ini` + `config.ini` parser, `env:` secret indirection, `--init`, `0600` permission check |
| `remote.blood` | Zero-credential cross-connection SQL macro expander, secret redactor, RO statement guard, AI remote catalog |
| `engine.blood` | ClickHouse HTTP/HTTPS client (`JSONCompact`, `query_id` cancel, `EXPLAIN indexes = 1`, Table Card) |
| `acp.blood` | Vendor-agnostic ACP stdio JSON-RPC client with dynamic `configOptions` model/effort discovery |
| `highlight.blood` | SQL + `@remote` syntax tokenizer, type classifier, live selection stats, schema & `@remote` autocomplete |
| `storage.blood` | Autosaved `.sql` tabs, JSONL history, recent `conn/db` MRU, AI prefs, RFC 4180 CSV export |
| `tunnel.blood` | Optional pluggable tunnel CLI lease + detached idle keeper (no-op unless configured) |
| `app.blood` / `view.blood` | Pure state machine + declarative `tui.View` layout and modals |
| `main.blood` | Native entrypoint, 3 parallel workers, cross-platform clipboard + OSC 52 fallback, headless CLI |

---

## Security & Contributing

- **Security:** See [SECURITY.md](SECURITY.md) for the credential threat model and private vulnerability reporting.
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- **License:** [MIT](LICENSE)
