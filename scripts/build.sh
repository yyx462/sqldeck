#!/bin/sh
# Build the native Blood binary and install it via atomic rename (macOS code-signature safe).
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN_DIR="$ROOT/bin"
mkdir -p "$BIN_DIR" "$HOME/.local/bin"

cd "$ROOT"
blood pkg fetch
blood check
blood lint
blood test
blood build sqldeck.main -o "$BIN_DIR/sqldeck.new"
mv -f "$BIN_DIR/sqldeck.new" "$BIN_DIR/sqldeck"
ln -sfn "$BIN_DIR/sqldeck" "$HOME/.local/bin/sqldeck"
echo "installed native Blood binary: $HOME/.local/bin/sqldeck -> $BIN_DIR/sqldeck"
