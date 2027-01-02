# sqldeck

**A Vim-native terminal SQL IDE — DataGrip / DBeaver ergonomics in a single native binary, written 100% in [Blood](https://github.com/anomalyco/blood).**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Built in Blood](https://img.shields.io/badge/Built%20in-Blood%20v0.0.24-crimson.svg)](https://github.com/anomalyco/blood)

`sqldeck` brings a full multi-pane SQL workbench to your terminal: schema browser, Vim modal editor with schema-aware autocomplete, type-aligned results grid with visual selection stats and Array/JSON drill-down, **zero-credential cross-database joins**, and a vendor-agnostic **ACP (Agent Client Protocol)** AI copilot sidebar.

> **Engine status:** Native **ClickHouse** (HTTP & HTTPS / ClickHouse Cloud), pure-Blood **MySQL** (Wire Protocol v10 — zero local `mysql` CLI required), and local **SQLite** (via `sqlite3` CLI with read-only URI safety and BLOB-safe `.mode quote` decoding) primary connections, plus federated cross-connection querying into **MySQL**, **ClickHouse**, and **PostgreSQL** via `@remote` macros.

---

## Why sqldeck?

- **Vim-first, DataGrip-class workflow:** Full Vim NORMAL/INSERT editing (`hjkl`, `w/W/e/E/b/B/ge`, `f/F/t/T/;`, `%`, `d/c/y` + motions & text objects, `u`/`Ctrl+R`, `gt`/`gT` tabs), auto-wrap / no-wrap with dynamic viewport cursor tracking (`Space l`), DataGrip-style **statement-at-cursor** execution (`F5` / `Ctrl+Enter`) and `EXPLAIN` (`F6` / `Space x`), per-connection tab & DB memory, cell-level results grid with `v`/`V` live selection stats (`n`, `uniq`, `sum`, `avg`, `min`, `max`), Table Cards (columns + DDL + sample rows), and clickable **Full / Copy / Paste** actions so text is never trapped behind `…`.
- **1-hop unified Conn + DB switching (`Space c`):** One fuzzy switcher across all ClickHouse and MySQL connections and their cached databases (multi-token search like `mysql app`, `Tab` to filter by connection) — skip separate connection and database pickers.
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
- **Vendor-agnostic ACP AI Copilot (`Space a` / `Space A`):** Connects to any stdio [Agent Client Protocol (ACP)](https://agentclientprotocol.com) agent (default: `opencode acp`, configurable via `config.ini` or `SQLDECK_ACP_CMD`). Automatically adapts SQL dialect (**ClickHouse** vs **MySQL**) and dynamically discovers available models and effort/thought levels directly from ACP `configOptions`—zero hardcoded vendor lock-in.
- **Instant startup, zero runtime dependencies:** Compiles to one native binary with a keep-alive HTTP/TLS reactor, pure-Blood MySQL wire protocol v10 client, parallel 1-RTT schema loading, 3 parallel workers (DB / AI / Utility), and cross-platform clipboard read/write (`pbcopy`/`pbpaste`, `wl-copy`/`wl-paste`, `xclip`/`xsel`, OSC 52 over SSH).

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

[local-sqlite]
type = sqlite
path = ~/data/app.sqlite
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

- **1-Hop `<Space>` Leader** (`Ctrl+Q` quit · `Ctrl+h/j/k/l` move pane focus):
  - Header pane tags `Sch[s]` · `Ed[e]` · `Res[r]` · `Ask[a]` — clickable, always visible (the focused pane's tag is lit), even when that pane is hidden or zoomed
  - **Position rulers:** every pane that can scroll shows a `│`/`█` scrollbar while its content overflows — editor, results (rows **and** columns), schema, AI output, cards — so you always see where you are
  - `F5` / `Ctrl+Enter` run statement at cursor · `Space x` / `F6` **EXPLAIN** statement at cursor (`EXPLAIN indexes = 1` on ClickHouse, `EXPLAIN` on MySQL)
  - `Space c` **Unified Conn + DB** fuzzy picker (`Tab` filter conn) · `Space @` **Remotes** picker (`Enter` insert `@conn.`, `Tab` discover remote tables) · `Space 1..9` direct connection jump
  - `Space e` focus Editor · `Space r` focus Results · `Space s` focus/open Schema · `Space a` focus/open AI Prompt · `Space A` AI actions (`m` model · `e` effort · `r` presets · `p` apply SQL · `s` ask selection · `v` EXPLAIN AI SQL · `n` new)
  - `Space t` toggle focused sidebar · `Space z` zoom pane · `Space y` copy focused pane · `Space f` expand full focused pane · `Space m` inspect full status/error message
  - `Space h` query history · `Space w` RO/RW toggle · `Space l` toggle editor auto-wrap / no-wrap · `Space b` tabs (`n` new · `x` close · `c` clear · `1..9`) · `Space ,` settings (`t` theme · `e` export CSV · `h/j/k/l` resize) · `Space ?` help
- **Editor & AI Prompt** (Vim NORMAL / INSERT; `Esc` stays in pane):
  - NORMAL: `i/a/o/O/I/A`, `h/j/k/l`, `w/W/e/E/b/B/ge`, `0/^/$`, `gg/G`, `f/F/t/T/;/,`, `%`, `d/c/y` + motions & text objects (`dw`/`de`/`cw`/`ciw`/`ci'`/`di(`/`dd`/`yy`), `D/C/S/s/x/X/r/J`, `p/P`, `u`/`Ctrl+R`, `gt`/`gT` tabs
  - INSERT: schema-aware completion pops up as you type (`Tab` accept · `↑`/`↓` pick · `Esc` close; `table.` lists its columns), `F5` / `Ctrl+Enter` run statement at cursor, `F6` EXPLAIN, `Ctrl+C` cancel running query
- **Mouse:** click anywhere in a pane to focus it (the editor keeps its NORMAL/INSERT mode; the AI prompt enters INSERT; a `/` row starts filtering; a table row is selected, `Enter` runs it); pills, tabs and cells are clickable and focus their pane; drag any pane boundary (`Schema | Center`, `Center | AI`, `Editor / Results`) to resize panes live; every bar is the same `┃` ruler and draggable — press its thumb or track and drag, horizontally too for result columns; wheel / trackpad scrolls whatever is under the pointer (results rows, swipe left/right for columns, editor, schema, AI output, an open card from anywhere) and always stops at the end of the content
- **Focused Pane Single-Key Shortcuts:**
  - **Schema:** `Enter` preview & immediately run `LIMIT 50` · `e` load SQL only · `i` Table Card (DDL + columns + 5 sample rows) · `/` grep tables · `y` copy `db.table` · `t` hide Schema
  - **Results:** `h/j/k/l`, `0/^/$`, `gg/G` move · `J`/`K`/`PgUp/PgDn` page · `Enter` Cell Card · `e` Row Card · `a` Array Drill-down · `w`/`W` widen col(s) · `/` filter · `y` cell · `yy` row · `v`/`V` visual stats + copy
  - **In a Card** (one at a time): `h/j/k/l` move to the neighbouring cell / row and the card follows · `J`/`K` scroll, offered only while the content overflows · `y`/`Y` copy · `Enter`/`e`/`Esc` close
  - **AI Output:** `j/k/J/K`/`PgUp/PgDn` scroll · `f` full-screen Text Inspector · `y` copy · `p`/`a` apply SQL · `v` EXPLAIN AI SQL · `m` model · `e` effort · `n` new · `t` hide AI

---

## Architecture

| File | Role |
|---|---|
| `package.blood` | Blood package manifest + explicit OS capability grants |
| `src/main.blood` | Native entrypoint, 3 parallel workers, cross-platform clipboard read/write + OSC 52 fallback, headless CLI |
| `src/config.blood` | `connections.ini` + `config.ini` parser (ClickHouse HTTP/S + MySQL + SQLite), `env:` secrets, `--init`, `0600` check |
| `src/storage.blood` | Autosaved per-connection `.sql` tabs, JSONL history, recent `conn/db` MRU, AI prefs, RFC 4180 CSV export |
| `src/tunnel.blood` | Optional pluggable tunnel CLI lease + detached live-PID idle keeper (no-op unless configured) |
| `src/acp.blood` | Vendor-agnostic ACP stdio JSON-RPC client with dynamic `configOptions` model/effort discovery & dialect-aware prompts |
| `src/engines/engine.blood` | ClickHouse HTTP/HTTPS client (`JSONCompact`, `query_id` cancel, `EXPLAIN indexes = 1`, Table Card) & statement-at-cursor parser |
| `src/engines/mysql.blood` | Pure-Blood MySQL Wire Protocol v10 client (`mysql_native_password` + `caching_sha2_password`, schema, `EXPLAIN`, Table Card, server-side `RO`, `KILL QUERY`) |
| `src/engines/sqlite.blood` | Local SQLite engine (`sqlite3` CLI, read-only URI mode, BLOB-safe `.mode quote` parser, schema skipping virtual tables, `EXPLAIN QUERY PLAN`, Table Card) |
| `src/engines/remote.blood` | Zero-credential cross-connection SQL macro expander, secret redactor, RO statement guard, AI remote catalog |
| `src/ui/app.blood` / `src/ui/view.blood` | Pure state machine + declarative `tui.View` layout, Text Inspector, unified Conn/DB picker, and modals |
| `src/ui/vim.blood` | Full Vim NORMAL motion, operator, and text-object engine + word-aware soft-wrap & dynamic viewport tracking |
| `src/ui/highlight.blood` | SQL + `@remote` syntax tokenizer, ClickHouse/MySQL type classifier, live selection stats, schema & `@remote` autocomplete |
| `tests/*_tests.blood` | Unit suites, `tui.TestApp` UI tests, and `tests/engine_contract_tests.blood` Engine × TUI contract verification |

---

## Security & Contributing

- **Security:** See [SECURITY.md](SECURITY.md) for the credential threat model and private vulnerability reporting.
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- **License:** [MIT](LICENSE)
