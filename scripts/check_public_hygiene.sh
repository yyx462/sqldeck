#!/bin/sh
# Deterministic public-repo hygiene gate: blocks personal paths, internal IPs/hosts,
# hardcoded personal AI vendor ladders, and version drift.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

fail=0

check_absent() {
    label="$1"
    pattern="$2"
    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        hits="$(git ls-files -z | xargs -0 grep -nE "$pattern" -- 2>/dev/null | grep -v '^scripts/check_public_hygiene\.sh:' || true)"
    else
        hits="$(grep -rnE "$pattern" \
            --exclude-dir=.git \
            --exclude-dir=.blood \
            --exclude-dir=bin \
            --exclude=".git" \
            --exclude="check_public_hygiene.sh" \
            . || true)"
    fi
    if [ -n "$hits" ]; then
        echo "FAIL [$label]:"
        echo "$hits"
        fail=1
    fi
}

check_absent "personal machine path" '(/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+)'
check_absent "private 192.168 IP" '192\.168\.[0-9]+\.[0-9]+'
check_absent "internal bastion or private env names" '(sea_hk|ck-amazon|ck-tk|db-95-rw|amazon_us|sql-buddy|db-tunnel|SQLV_DB_INI)'
check_absent "hardcoded personal AI vendor models" '(zhipuai-coding-plan|glm-5\.3-flash|glm-5\.4)'
check_absent "possible secret token" '(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})'

pkg_ver="$(sed -n 's/^[[:space:]]*version:[[:space:]]*"\([^"]*\)".*/\1/p' package.blood | head -n 1)"
app_ver="$(sed -n 's/^pub const APP_VERSION: str = "\([^"]*\)".*/\1/p' src/main.blood | head -n 1)"
if [ -z "$pkg_ver" ] || [ "$pkg_ver" != "$app_ver" ]; then
    echo "FAIL [version mismatch]: package.blood='$pkg_ver' vs src/main.blood='$app_ver'"
    fail=1
fi

if [ "$fail" -ne 0 ]; then
    exit 1
fi
echo "ok: public hygiene passed (version $pkg_ver)"
