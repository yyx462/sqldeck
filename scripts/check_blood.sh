#!/usr/bin/env bash
# Rule: Blood typecheck, lint (0 findings), and unit/TUI tests must pass.
set -euo pipefail
cd "$(dirname "$0")/.."

blood check
blood lint
blood test
echo "OK: blood check, lint, and test passed"
