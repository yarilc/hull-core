# Tasks

## 1. Product version identity and `--hull-version` (`hull-core`)

- [x] 1.1 Create root `VERSION` containing `1.0.0` (single-line SemVer with LF) and add `VERSION` to `MANIFEST` in `setup/common.py`; verify `python3 -I -B setup/common.py --manifest` emits `VERSION`.
- [x] 1.2 Implement `--hull-version` in `launcher/core.sh` (handled before host engine, Python, or setup checks, printing `<name> <version>`, failing closed on missing/malformed `VERSION`) and document `--hull-version` in `--hull-help`; verify with `tests/test_launcher.py` and `tests/test_setup.py`.
- [ ] 1.3 Implement native `--hull-version` in `launcher/macos/entry.py` without invoking `podman` or starting the Podman Machine, and verify with `tests/test_macos_launcher.py`.
- [x] 1.4 Implement native `--hull-version` in `launcher/windows/core.ps1` without invoking `wsl.exe` or `podman.exe`, and verify with `tests/windows/shim_tests.ps1` (via `bash tools/powershell.sh .` or PowerShell unit run).

## 2. Deterministic release packager and shared GitHub Actions (`hull-core`)

- [x] 2.1 Create `.github/scripts/package_release.py` to build `<name>-vX.Y.Z.tar.gz`, `<name>-vX.Y.Z.zip`, and `SHA256SUMS` from `setup/common.py --manifest`, `<name>.ps1`, `launcher/windows/*.ps1`, `LICENSE`, `README.md`, `CHANGELOG.md`, and user-facing `docs/` (excluding `tests/`, `openspec/`, `tools/`, `.github/`, enforcing LF line endings and executable bits on shell scripts); add `tests/test_release_packaging.py` and verify all packaging assertions pass.
- [x] 2.2 Create shared `.github/workflows/ci.yml` (push to `main` and pull requests) and `.github/workflows/release.yml` (tag push `v*.*.*`) using full 40-character commit SHAs for every external action, least-privilege permissions, tag/VERSION/CHANGELOG matching checks, `actions/attest-build-provenance`, and `gh release create`; verify workflow syntax and alignment rules (`tests/test_alignment.py` with zero agent identifiers in `.github/`).
- [x] 2.3 Add `.github` to `SHARED_DIRECTORIES` and `tests/test_release_packaging.py` to `SHARED_TESTS` in `tests/test_alignment.py`, update `tools/test-areas.json` to map `.github/`, `VERSION`, `CHANGELOG.md`, and `tests/test_release_packaging.py`, and verify `tests/test_areas.py` and `tests/test_alignment.py` pass.

## 3. Documentation templates, changelog, and `hull-ref-6` tag (`hull-core`)

- [x] 3.1 Update `docs/templates/README.md.tmpl` (concise GitHub Releases download + `SHA256SUMS` verification instructions alongside `git clone`, keeping rendered READMEs <= 160 lines) and `tools/render_docs.py` (include `--hull-version` in the Everyday Usage table), re-render docs, and verify `python3 -I tools/render_docs.py --check` and `tests/test_render_docs.py` pass.
- [x] 3.2 Create `hull-core/CHANGELOG.md` following Keep a Changelog with a `## [1.0.0]` entry summarizing the `1.0.0` release baseline; verify formatting and `CHANGELOG` validation helper in `.github/scripts/package_release.py`.
- [x] 3.3 Run every session-available check printed by `python3 -I tools/select-tests.py --tag hull-ref-5` (including `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .`, `git diff --check`, `python3 -I tools/legacy-names.py`, and `python3 -B tools/parallel_tests.py` with `HULL_TEST_TMPDIR` on private storage), record results and unavailable checks in `docs/validation.md`, update the `hull-core` row in `docs/network-contract.md`, merge to `main`, and create annotated tag `hull-ref-6`.

## 4. Propagate `hull-ref-6` and complete `1.0.0` hygiene across the 5 wrappers

- [ ] 4.1 For each wrapper (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`), run `python3 -I tools/propagate.py ../<wrapper> hull-ref-5 hull-ref-6` (dry run first, then `--apply`), add `'.github'` to `CLOSED_DIRECTORIES` in each `tests/test_reference_copy.py`, and verify `tests/test_reference_copy.py` and `tests/test_alignment.py` pass.
- [ ] 4.2 Create root `VERSION` (`1.0.0` with LF) in all five wrapper repositories and verify `<wrapper>.sh --hull-version` prints `<wrapper> 1.0.0` in each checkout.
- [ ] 4.3 Add Keep-a-Changelog `CHANGELOG.md` with `## [1.0.0]` in `hull-amber`, `hull-jade`, and `hull-slate`, and consolidate existing `Unreleased` notes under `## [1.0.0]` in `hull-cobalt/CHANGELOG.md` and `hull-quartz/CHANGELOG.md` (preserving `hull-quartz/.version` `1.8.0` as the Pi CLI version distinct from wrapper `1.0.0`); verify release-note extraction succeeds for every wrapper.
- [ ] 4.4 Fix the MIT copyright line in `hull-quartz/LICENSE` to `Copyright (c) 2026 Yari Latini Corazzini` and verify all six `LICENSE` files share identical copyright attribution.
- [ ] 4.5 Synchronize the six-row parity table in `docs/network-contract.md` across `hull-core` and all five wrapper repositories to reflect `hull-ref-6`, run each wrapper's adoption checklist and `python3 -I ../hull-core/tools/legacy-names.py .`, record validation results in each `docs/validation.md`, commit, and merge `adopt-hull-ref-6` into `main`.

## Follow-up after closure

- Run host runner modes (`python3 -I tools/select-tests.py --full` in `hull-core` and `bash tools/adoption-run.sh` for each wrapper) on native Linux and WSL, `tools/windows-validate.ps1` on Windows PowerShell 5.1, and the Apple Silicon checklist including `<name> --hull-version` from installed commands.
- Push `main` and `hull-ref-6` on all six repositories to GitHub and verify `.github/workflows/ci.yml` passes on every repository.
- Create and push annotated `v1.0.0` tags on all six repositories (`git tag -a v1.0.0 -m "<name> 1.0.0" && git push origin v1.0.0`) and verify `.github/workflows/release.yml` publishes all six GitHub Releases with `.tar.gz`, `.zip`, `SHA256SUMS`, build provenance attestations, and release notes.
- Verify `gh attestation verify` against downloaded release archives and test fresh installation/setup from the released archives on Linux, macOS, and Windows.
