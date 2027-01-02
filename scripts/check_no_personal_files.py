#!/usr/bin/env python3
"""Rule: no personal or local agent configuration files are tracked in git."""
import pathlib
import subprocess
import sys

FORBIDDEN_NAMES = {".yyx-meta.json", "TASK.md", ".DS_Store", ".env", ".env.local"}
FORBIDDEN_PREFIXES = (".whl/teams/", ".opencode/")

files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
failures = []

for rel in files:
    name = pathlib.PurePosixPath(rel).name
    if name in FORBIDDEN_NAMES or rel.startswith(FORBIDDEN_PREFIXES):
        failures.append(f"{rel}:1: forbidden personal file tracked in git")

if failures:
    print("\n".join(failures))
    sys.exit(1)

print(f"OK: no personal files tracked ({len(files)} files)")
