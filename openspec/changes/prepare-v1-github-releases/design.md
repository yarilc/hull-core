# Design

## Context

See `proposal.md` for motivation and scope. `hull-core` serves as the single reference repository for shared launcher, setup, network, and documentation templates adopted by `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` via annotated `hull-ref-N` tags and `tools/propagate.py`.

Key constraints from the current codebase:
- `setup/` and `launcher/` do not depend on `.git` at runtime; setup and Windows `--hull-install` already compute their exact runtime file set via `python3 -I -B setup/common.py --manifest` plus `<name>.ps1` and `launcher/windows/*.ps1`.
- `tests/test_alignment.py` enforces byte-identical propagation across `SHARED_DIRECTORIES` and `SHARED_TESTS`, forbids agent identifiers in shared files, and verifies LF line endings across tracked text files.
- `tests/test_areas.py` fails whenever any tracked file in `hull-core` is uncovered by `tools/test-areas.json`.
- `tests/test_render_docs.py` enforces a 160-line maximum on rendered `README.md` files.
- All six GitHub repositories (`yarilc/hull-*`) are public and keep container image builds local on the operator host under explicit `<PREFIX>_MAINTENANCE=1`.

## Goals / Non-Goals

**Goals:**
- Keep `hull-core` as the single source of truth for shared CI workflows, release packaging scripts, and `--hull-version` launcher logic.
- Ship deterministic, LF-clean `.tar.gz` and `.zip` release archives with `SHA256SUMS` and public GitHub Build Provenance Attestations on `v*.*.*` tags.
- Preserve the existing local-build security model, `hull-ref-N` propagation workflow, and wrapper independence for future patch releases.

**Non-Goals:**
- Pushing prebuilt container images to GHCR or weakening `<PREFIX>_MAINTENANCE=1`.
- Releasing or tagging the eight standalone `*-toolchain` repositories.
- Running container runtime suites inside standard GitHub-hosted Ubuntu runners where nested rootless Podman/Landlock prerequisites do not apply.

## Decisions

### D1: Separate `hull-ref-N` propagation tags from `vX.Y.Z` product release tags
`hull-ref-N` remains exclusively on `hull-core` as the internal shared-code adoption marker required by `tools/propagate.py` and `tests/test_reference_copy.py`. Product releases use annotated SemVer tags `vX.Y.Z` (starting at `v1.0.0`) on each of the six repositories.
- *Alternative considered*: Reusing `hull-ref-N` as product versions or coupling all six repos to one monotonic tag. Rejected because wrapper-only updates (such as bumping an agent CLI pin in `hull-cobalt` or `hull-jade`) must be able to release `v1.0.1` independently without bumping `hull-core`.

### D2: Root `VERSION` file per repository, included in `MANIFEST` and excluded from `test_reference_copy.py`
Each repository tracks a top-level `VERSION` file containing a single-line SemVer string (`1.0.0`) ending in LF. `setup/common.py` adds `VERSION` to `MANIFEST`, so Linux, macOS, and Windows protected installations copy it into the active release directory.
- *Rationale*: A plain single-line text file can be read directly in Bash (`launcher/core.sh`), Python (`launcher/macos/entry.py`), and PowerShell (`launcher/windows/core.ps1`) with zero JSON/YAML parsing overhead, does not collide with `hull-quartz/.version` (which pins the Pi CLI `1.8.0`), and stays outside `tests/test_reference_copy.py` so each repo versions independently.

### D3: Native `--hull-version` dispatch before engine, WSL, or Podman Machine calls
Each entry point handles `--hull-version` immediately alongside `--hull-help`:
- `launcher/core.sh`: prints `<name> <version>` from the checkout/installation `VERSION` file before Podman, Python, or setup checks; fails closed if `VERSION` is missing or does not match `^[0-9]+\.[0-9]+\.[0-9]+([+-][A-Za-z0-9.-]+)?$`.
- `launcher/macos/entry.py`: reads `VERSION` from the Mac private copy (`~/.local/lib/<name>`) or checkout and prints `<name> <version>` without touching the Podman Machine.
- `launcher/windows/core.ps1`: reads `VERSION` from the installed `%LOCALAPPDATA%\Programs\<name>` folder or checkout and prints `<name> <version>` without invoking `wsl.exe` or `podman.exe`.
- *Alternative considered*: Delegating `--hull-version` through WSL or the macOS guest. Rejected because `--hull-version` should work instantaneously even when WSL or the VM is stopped.

### D4: Propagate `.github/` through `SHARED_DIRECTORIES` and `CLOSED_DIRECTORIES`
Add `.github` to `SHARED_DIRECTORIES` in `tests/test_alignment.py` (and `CLOSED_DIRECTORIES` in wrapper `tests/test_reference_copy.py`), keeping all files inside `.github/` strictly agent-neutral (deriving wrapper names, prefixes, and pinned CLI summaries dynamically from `agent/profile.json`, `Containerfile`, and `.version` if present).
- *Rationale*: Running `tools/propagate.py` for `hull-ref-6` propagates `.github/workflows/ci.yml`, `.github/workflows/release.yml`, and `.github/scripts/package_release.py` byte-for-byte to all five wrappers without manual duplication.

### D5: Deterministic release packaging driven by `setup/common.py --manifest`
`.github/scripts/package_release.py` builds release archives from the repository root using:
1. `python3 -I -B setup/common.py --manifest` (covers `agent/`, `launcher/`, `network/`, `setup/`, `Containerfile`, `.containerignore`, `VERSION`, `<name>.sh`, and `PROFILE.install_files`);
2. `<name>.ps1` and `launcher/windows/*.ps1`;
3. `LICENSE`, `README.md`, `CHANGELOG.md`, and user-facing `docs/` guides (excluding `docs/templates/`, `docs/validation.md`, `docs/propagation.md`, `docs/launcher-test-map.md`, or keeping only operator guides — while excluding `tests/`, `openspec/`, `tools/`, and `.github/`).
Both `<name>-vX.Y.Z.tar.gz` (with a `<name>-vX.Y.Z/` top-level directory, sorted members, deterministic mtime from `SOURCE_DATE_EPOCH`, POSIX executable bits on `*.sh` and entrypoints) and `<name>-vX.Y.Z.zip` (same structure, LF verified on all text files so Windows users never hit `.gitattributes` CRLF rejections) are emitted alongside `SHA256SUMS`.

### D6: Hardened GitHub Actions (`ci.yml` and `release.yml`)
- **Action pinning & permissions**: Every external action (`actions/checkout`, `actions/setup-python`, `actions/attest-build-provenance`, ShellCheck / PowerShell tooling or pinned container checks) is pinned to a full 40-character commit SHA. `ci.yml` uses `contents: read`; `release.yml` uses `contents: write`, `id-token: write`, and `attestations: write`.
- **`ci.yml` (push to `main`, `pull_request`)**: Verifies LF line endings (`git diff --check` / alignment check), `tools/render_docs.py --check`, `tools/legacy-names.py` (where present or via alignment checks), ShellCheck, PSScriptAnalyzer + `tests/windows/shim_tests.ps1`, and host unit tests (`python3 -B tools/parallel_tests.py` in `hull-core`, or host-safe unit discovery in wrappers without assuming sibling `../hull-core` or container images).
- **`release.yml` (push tag `v*.*.*`)**: Verifies the pushed tag is an annotated/SemVer tag matching `v$(cat VERSION)`, verifies `CHANGELOG.md` contains a `## [X.Y.Z]` section, runs the CI gate, executes `.github/scripts/package_release.py`, generates build provenance attestations (`actions/attest-build-provenance`) for `.tar.gz`, `.zip`, and `SHA256SUMS`, and publishes the GitHub Release via `gh release create` with the extracted `CHANGELOG.md` notes plus a generated summary of pinned runtime components (`Node`, `OpenSpec`, and wrapper CLI version).

### D7: Coordinated 1.0.0 rollout sequence
1. Implement all changes in `hull-core` on a feature branch, run `python3 -I tools/select-tests.py --tag hull-ref-5` checks available in session, update `docs/validation.md` and `hull-core` parity row, merge to `main`, and tag `hull-ref-6`.
2. Propagate `hull-ref-6` into each of the five wrappers (`tools/propagate.py ../hull-<name> hull-ref-5 hull-ref-6 --apply`), update `CLOSED_DIRECTORIES` in each `tests/test_reference_copy.py`, set `VERSION` to `1.0.0`, add/consolidate `CHANGELOG.md` `[1.0.0]`, fix `hull-quartz/LICENSE` copyright (`Yari Latini Corazzini`), and align `docs/network-contract.md` parity rows across all six repos.
3. Operator pushes `main` and `hull-ref-6` to GitHub, verifies `ci.yml` green across all six public repositories, then tags and pushes `v1.0.0` on each repository to trigger `release.yml`.

## Risks / Trade-offs

- **Risk**: `tests/test_areas.py` fails in `hull-core` if `.github/`, `VERSION`, `CHANGELOG.md`, or `tests/test_release_packaging.py` are not mapped.
  -> **Mitigation**: Update `tools/test-areas.json` in the same change before running `select-tests.py` and `parallel_tests.py`.
- **Risk**: Rendered `README.md` exceeds the 160-line check in `tests/test_render_docs.py` after adding GitHub Releases download instructions.
  -> **Mitigation**: Keep the download snippet in `docs/templates/README.md.tmpl` concise and run `python3 -I tools/render_docs.py --check` and `tests/test_render_docs.py` across all six profile previews.
- **Risk**: Wrapper CI (`ci.yml` / `release.yml`) runs in a single-repo checkout without `../hull-core` present, which could fail `tests/test_reference_copy.py` if sibling comparison is required unconditionally.
  -> **Mitigation**: Ensure `tests/test_reference_copy.py` in wrappers verifies the local SHA-256 `MANIFEST` unconditionally and skips only the `../hull-core` sibling comparison when the sibling directory is absent (already standard behavior, verified explicitly in tests).
- **Risk**: `hull-quartz/.version` (`1.8.0`) vs `VERSION` (`1.0.0`) confusion, or breaking existing `hull-cobalt` / `hull-quartz` `CHANGELOG.md` history.
  -> **Mitigation**: Explicitly distinguish `VERSION` (wrapper release) from `.version` (Pi CLI pin) in `CHANGELOG.md` and release notes, and consolidate existing `Unreleased` sections cleanly under `[1.0.0]`.
- **Risk**: Including `.github/` in `MANIFEST` would copy CI workflows into end-user `~/.local/lib/<name>` installations.
  -> **Mitigation**: Keep `.github/` in `SHARED_DIRECTORIES` (for `propagate.py`) only, never in `setup/common.py` `MANIFEST`.
