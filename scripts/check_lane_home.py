#!/usr/bin/env python3
"""Rule: scripts/ holds only wired check_* scripts plus the documented allowlist."""
import pathlib
import re
import sys

ALLOWED_NON_CHECK = {"build.sh"}
SUPPORTED_EXTS = {".sh", ".py"}

scripts_dir = pathlib.Path("scripts")
check_sh = pathlib.Path("check.sh")
failures = []

if not scripts_dir.is_dir():
    print("scripts:1: missing scripts/ directory")
    sys.exit(1)

if not check_sh.is_file():
    print("check.sh:1: missing check.sh aggregator")
    sys.exit(1)

check_sh_text = check_sh.read_text(encoding="utf-8")
if "scripts/check_*.sh" not in check_sh_text or "scripts/check_*.py" not in check_sh_text:
    failures.append("check.sh:1: must run both scripts/check_*.sh and scripts/check_*.py globs")

check_count = 0
for entry in sorted(scripts_dir.iterdir()):
    if not entry.is_file():
        continue
    name = entry.name
    if not name.startswith("check_"):
        if name not in ALLOWED_NON_CHECK:
            failures.append(f"scripts/{name}:1: stray non-check file in lane home")
        continue
    if entry.suffix not in SUPPORTED_EXTS:
        failures.append(
            f"scripts/{name}:1: unsupported check extension {entry.suffix!r} (use .sh or .py)"
        )
        continue
    check_count += 1

for m in re.finditer(r"scripts/(check_[A-Za-z0-9_.-]+\.(?:sh|py))", check_sh_text):
    ref = pathlib.Path("scripts") / m.group(1)
    if not ref.is_file():
        failures.append(f"check.sh:1: ghost check reference {ref}")

if failures:
    print("\n".join(failures))
    sys.exit(1)

print(f"OK: lane home clean ({check_count} checks, {len(ALLOWED_NON_CHECK)} allowlisted)")
