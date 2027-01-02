#!/usr/bin/env python3
"""Rule: TASK.md must stay listed in .gitignore so task-local notes are never committed."""
import pathlib
import sys

gi = pathlib.Path(".gitignore")
if not gi.is_file():
    print(".gitignore:1: missing .gitignore (must ignore TASK.md)")
    sys.exit(1)

entries = {line.strip().rstrip("/") for line in gi.read_text(encoding="utf-8").splitlines()}
if "TASK.md" not in entries and "/TASK.md" not in entries:
    print(".gitignore:1: TASK.md missing — add TASK.md so task-local notes are never committed")
    sys.exit(1)

print("OK: TASK.md is gitignored")
