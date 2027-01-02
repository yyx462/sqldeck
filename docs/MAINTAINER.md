# Maintainer Playbook (Public PR Triage & Replies)

Operational checklist and saved reply templates for handling public issues and pull requests on `sqldeck`.

## PR Triage Checklist (Before Reviewing Code)

1. **CI green?** `blood check`, `blood lint` (0 findings), `blood test`, and `scripts/check_public_hygiene.sh` must all pass.
2. **Scope fit?** Does it keep `sqldeck` fast, Vim-native, config-driven, and vendor-agnostic?
3. **Security check:**
   - Could secrets leak into tabs, history, toast messages, logs, or AI prompts?
   - Does `package.blood` add any new OS capability (`Process`, `Net`, `Fs`) or FFI grant? Scrutinize every grant change.
   - Any changes to `.github/workflows/`? Inspect carefully before approving CI runs from first-time forks.
4. **Tests included?** Logic changes need unit tests; UI/keymap changes need `tui.TestApp` tests in `tests/app_tests.blood`.

## Saved Reply Templates

### 1. Welcome First-Time Contributor (Needs Minor Follow-Up)
> Thanks for the PR and for giving Blood / `sqldeck` a spin!
>
> The direction looks solid. Before merging, could you:
> - [ ] Add a focused test in `tests/*_tests.blood` covering the new behavior
> - [ ] Run `blood check && blood lint && blood test` locally
>
> Happy to merge once those are green.

### 2. Bug Report Without Reproduction
> Thanks for reporting this! To fix it cleanly, could you share:
> 1. `sqldeck --version` and OS/terminal emulator
> 2. Minimal SQL or steps to reproduce (with any real credentials/hosts redacted)
> 3. Exact error text shown in the Results pane or CLI stderr

### 3. Polite Decline — Out of Scope
> Thanks for putting time into this proposal!
>
> We're keeping `sqldeck` focused on a lean, fast, config-driven core without heavy runtime dependencies or vendor-specific presets. Because this adds maintenance surface outside that scope, I'm going to close this PR/issue rather than leave it hanging.
>
> If there's a small config hook that lets you wire this locally via `~/.config/sqldeck/config.ini`, I'd be happy to discuss that in an issue!

### 4. Unverified / Drive-By AI-Generated PR
> Thanks for the interest in `sqldeck`. This PR appears unverified (failing checks / unrelated edits / missing tests) and doesn't match the repo's conventions.
>
> Per `CONTRIBUTING.md`, please make sure you've reviewed every line, tested the change locally with `blood check && blood lint && blood test`, and scoped the diff to a single issue. Feel free to reopen or submit a focused PR once verified.

## Release Checklist

1. Bump `version` in `package.blood` and `APP_VERSION` in `src/main.blood` (must match — enforced by `scripts/check_public_hygiene.sh`).
2. Run `./scripts/check_public_hygiene.sh && ./scripts/build.sh`.
3. Update release notes and tag:
   ```sh
   git tag -a v0.4.0 -m "sqldeck v0.4.0"
   git push origin v0.4.0
   ```
4. Verify `.github/workflows/release.yml` publishes `darwin-arm64`, `linux-x86_64`, and `SHA256SUMS.txt`.
