# Contributing to sqldeck

Thanks for your interest in contributing to **sqldeck**!

## Prerequisites

- [Blood](https://github.com/anomalyco/blood) `v0.0.24` (see `package.lock` for the pinned stdlib/UI commit)
- Optional: Docker (for the 60-second ClickHouse + MySQL sandbox in `docker-compose.demo.yml`)

## Development Workflow

```sh
blood pkg fetch                  # fetch and verify locked dependencies once
blood check                      # type & effect check
blood lint                       # static lint (must be 0 findings)
blood test                       # unit + headless tui.TestApp suite
./scripts/check_public_hygiene.sh # personal-info, secret, and version check
./scripts/build.sh               # full check + lint + test + native build
```

## Guidelines

- **Keep it small and verifiable:** One logical change per PR, accompanied by unit or `tui.TestApp` tests.
- **No personal or vendor lock-in:** Do not hardcode personal file paths, private IPs (`192.168.*`), internal CLIs, or specific AI vendor models. Put personalization behind `~/.config/sqldeck/config.ini`.
- **No secrets in tests or fixtures:** Use RFC 5737/generic addresses (`10.0.0.x`, `198.51.100.x`) and placeholder names (`ch-prod`, `mysql-app`).
- **UI changes:** Add a `tui.TestApp` test in `tests/app_tests.blood` proving the layout renders without truncation (`…`) and handles keybindings cleanly.
- **Zero lint warnings:** CI enforces `blood lint` with 0 findings.

## AI-Assisted Pull Requests

AI-assisted PRs are welcome **if** you:
1. Understand and review every line of the diff yourself.
2. Run `blood check && blood lint && blood test` and `./scripts/check_public_hygiene.sh` locally.
3. Disclose AI assistance honestly in the PR description and explain how you verified the behavior on a real artifact.

Drive-by, unverified PRs or broad refactors without an open issue may be closed without review.

## Scope & Architecture

Before starting a large feature (e.g., a new database wire protocol or major UI redesign), open an issue first so we can align on design and keep `sqldeck` fast and minimal.
