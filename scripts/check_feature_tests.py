#!/usr/bin/env python3
"""Rule: keep Blood sources in src/ and tests in tests/, paired with verification tests.

Invariant 1 (layout + module-to-test pairing): no *.blood file except package.blood
lives at the repo root, and every module under src/ outside EXEMPT_MODULES has a
matching tests/<stem>_tests.blood containing at least one test block.

Invariant 2 (branch diff gate): when production *.blood files under src/ change
relative to origin/main (or main) or in the working tree, at least one file under
tests/*_tests.blood must also be updated. UI/state edits (app.blood, view.blood)
require a tui.TestApp contract test in the updated test files; engine/config edits
require updating tests/engine_contract_tests.blood (when present) or the matching
tests/<stem>_tests.blood.
"""
import pathlib
import re
import subprocess
import sys

EXEMPT_MODULES = {"main.blood", "view.blood", "tunnel.blood"}
ENGINE_FILES = {"config.blood", "engine.blood", "mysql.blood", "sqlite.blood"}
UI_FILES = {"app.blood", "view.blood"}
TEST_DEF_RE = re.compile(r'^\s*test\s+"', re.MULTILINE)


def git_lines(args):
    res = subprocess.run(["git", *args], capture_output=True, text=True)
    if res.returncode != 0:
        return None
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def detect_base():
    for ref in ("origin/main", "main"):
        mb = git_lines(["merge-base", "HEAD", ref])
        if mb:
            return mb[0]
    return None


def main():
    failures = []
    root = pathlib.Path(".")

    # Invariant 1a: no stray *.blood files at repo root (except package.blood).
    for p in sorted(root.glob("*.blood")):
        if p.name != "package.blood":
            failures.append(
                f"{p.name}:1: place source files under src/ and test files under tests/"
            )

    # Invariant 1b: every src/**/*.blood module (outside EXEMPT_MODULES) pairs with tests/<stem>_tests.blood.
    src_dir = root / "src"
    tests_dir = root / "tests"
    paired_count = 0
    if not src_dir.is_dir():
        failures.append("src:1: missing src/ directory for Blood sources")
    else:
        for p in sorted(src_dir.rglob("*.blood")):
            rel = p.relative_to(root).as_posix()
            if p.name.endswith("_tests.blood"):
                failures.append(f"{rel}:1: place test files under tests/ instead of src/")
                continue
            if p.name in EXEMPT_MODULES:
                continue
            test_path = tests_dir / f"{p.stem}_tests.blood"
            if not test_path.is_file():
                failures.append(
                    f"{rel}:1: missing sibling verification test file tests/{test_path.name}"
                )
                continue
            test_text = test_path.read_text(encoding="utf-8")
            if not TEST_DEF_RE.search(test_text):
                failures.append(
                    f"tests/{test_path.name}:1: verification test file contains no `test \"...\"` block"
                )
                continue
            paired_count += 1

    # Invariant 2: branch + working-tree diff gate.
    changed = set()
    base = detect_base()
    if base:
        diff_committed = git_lines(["diff", "--name-only", f"{base}..HEAD"])
        if diff_committed:
            changed.update(diff_committed)
    for extra in (
        ["diff", "--name-only", "--cached"],
        ["diff", "--name-only"],
        ["ls-files", "--others", "--exclude-standard"],
    ):
        lines = git_lines(extra)
        if lines:
            changed.update(lines)

    prod_blood = sorted(
        rel for rel in changed
        if rel.startswith("src/") and rel.endswith(".blood") and not rel.endswith("_tests.blood")
    )
    test_blood = sorted(
        rel for rel in changed
        if rel.startswith("tests/") and rel.endswith("_tests.blood")
    )

    if prod_blood:
        if not test_blood:
            for rel in prod_blood:
                failures.append(
                    f"{rel}:1: production code changed without updating any tests/*_tests.blood verification suite"
                )
        else:
            test_texts = {
                t: (root / t).read_text(encoding="utf-8")
                for t in test_blood
                if (root / t).is_file()
            }
            touched_ui = [
                rel for rel in prod_blood
                if pathlib.PurePosixPath(rel).name in UI_FILES
            ]
            if touched_ui and not any("tui.TestApp" in txt for txt in test_texts.values()):
                for rel in touched_ui:
                    failures.append(
                        f"{rel}:1: UI/state change requires a tui.TestApp contract test update in tests/*_tests.blood"
                    )

            engine_contract_rel = "tests/engine_contract_tests.blood"
            has_engine_contract = (root / engine_contract_rel).is_file()
            if has_engine_contract:
                touched_engine = []
                for rel in prod_blood:
                    name = pathlib.PurePosixPath(rel).name
                    stem = pathlib.PurePosixPath(rel).stem
                    sibling_exists = (tests_dir / f"{stem}_tests.blood").is_file()
                    if name in ENGINE_FILES or (
                        name not in EXEMPT_MODULES
                        and name not in UI_FILES
                        and not sibling_exists
                    ):
                        touched_engine.append(rel)
                for rel in touched_engine:
                    stem = pathlib.PurePosixPath(rel).stem
                    sibling_rel = f"tests/{stem}_tests.blood"
                    if engine_contract_rel not in test_blood and sibling_rel not in test_blood:
                        failures.append(
                            f"{rel}:1: engine/config change requires updating {engine_contract_rel} or {sibling_rel}"
                        )

    if failures:
        print("\n".join(failures))
        sys.exit(1)

    print(
        f"OK: feature verification tests clean ({paired_count} modules paired; "
        f"{len(prod_blood)} prod files changed)"
    )


if __name__ == "__main__":
    main()
