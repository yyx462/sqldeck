#!/usr/bin/env python3
"""Rule: every module and every engine/feature change must carry verification tests.

Invariant 1 (module-to-test pairing): every top-level *.blood module outside
EXEMPT_MODULES has a sibling <stem>_tests.blood containing at least one test block.

Invariant 2 (branch diff gate): when production *.blood files change relative to
origin/main (or main) or in the working tree, at least one *_tests.blood file must
also be updated. UI/state edits (app.blood, view.blood) require a tui.TestApp
contract test in the updated test files; engine/config edits require updating
engine_contract_tests.blood (when present) or the matching <stem>_tests.blood.
"""
import pathlib
import re
import subprocess
import sys

EXEMPT_MODULES = {"package.blood", "main.blood", "view.blood", "tunnel.blood"}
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

    # Invariant 1: module-to-test pairing.
    paired_count = 0
    for p in sorted(root.glob("*.blood")):
        name = p.name
        if name.endswith("_tests.blood") or name in EXEMPT_MODULES:
            continue
        test_path = root / f"{p.stem}_tests.blood"
        if not test_path.is_file():
            failures.append(f"{name}:1: missing sibling verification test file {test_path.name}")
            continue
        test_text = test_path.read_text(encoding="utf-8")
        if not TEST_DEF_RE.search(test_text):
            failures.append(f"{test_path.name}:1: sibling test file contains no `test \"...\"` block")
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

    top_blood = {
        rel for rel in changed
        if "/" not in rel and rel.endswith(".blood") and rel != "package.blood"
    }
    prod_blood = sorted(rel for rel in top_blood if not rel.endswith("_tests.blood"))
    test_blood = sorted(rel for rel in top_blood if rel.endswith("_tests.blood"))

    if prod_blood:
        if not test_blood:
            for rel in prod_blood:
                failures.append(
                    f"{rel}:1: production code changed without updating any *_tests.blood verification suite"
                )
        else:
            test_texts = {
                t: (root / t).read_text(encoding="utf-8")
                for t in test_blood
                if (root / t).is_file()
            }
            touched_ui = [f for f in prod_blood if f in UI_FILES]
            if touched_ui and not any("tui.TestApp" in txt for txt in test_texts.values()):
                for rel in touched_ui:
                    failures.append(
                        f"{rel}:1: UI/state change requires a tui.TestApp contract test update in *_tests.blood"
                    )

            has_engine_contract = (root / "engine_contract_tests.blood").is_file()
            if has_engine_contract:
                touched_engine = [
                    f for f in prod_blood
                    if f in ENGINE_FILES or (
                        f not in EXEMPT_MODULES
                        and f not in UI_FILES
                        and not (root / f"{pathlib.PurePosixPath(f).stem}_tests.blood").is_file()
                    )
                ]
                for rel in touched_engine:
                    sibling = f"{pathlib.PurePosixPath(rel).stem}_tests.blood"
                    if "engine_contract_tests.blood" not in test_blood and sibling not in test_blood:
                        failures.append(
                            f"{rel}:1: engine/config change requires updating engine_contract_tests.blood or {sibling}"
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
