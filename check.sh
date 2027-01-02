#!/usr/bin/env bash
# sqldeck verification lane — one aggregator, one rule per script.
# Full ./check.sh is the commit/PR contract.
# Optional substring filter (./check.sh <substr>) is for mid-work iteration speed only.
set -euo pipefail
cd "$(dirname "$0")"

FILTER="${1:-}"
failed=0
matched=0

for c in scripts/check_*.sh scripts/check_*.py; do
  [ -e "$c" ] || continue
  [ -z "$FILTER" ] || [[ "$c" == *"$FILTER"* ]] || continue
  matched=1
  echo "== $c"
  case "$c" in
    *.py) python3 "$c" || failed=1 ;;
    *.sh) bash "$c" || failed=1 ;;
  esac
done

if [ -n "$FILTER" ] && [ "$matched" -eq 0 ]; then
  echo "no checks matched filter '$FILTER'" >&2
  exit 1
fi

exit "$failed"
