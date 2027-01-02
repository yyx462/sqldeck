#!/usr/bin/env python3
"""Rule: AGENTS.md must carry the #verify pointer to ./check.sh."""
import pathlib
import sys

if not pathlib.Path("check.sh").is_file():
    print("check.sh:1: missing verification lane entry point")
    sys.exit(1)

agents = pathlib.Path("AGENTS.md")
if not agents.is_file():
    print("AGENTS.md:1: missing AGENTS.md with #verify pointer to ./check.sh")
    sys.exit(1)

text = agents.read_text(encoding="utf-8")
if "#verify" not in text or "./check.sh" not in text:
    print("AGENTS.md:1: missing #verify pointer to ./check.sh")
    sys.exit(1)

print("OK: AGENTS.md points at ./check.sh")
