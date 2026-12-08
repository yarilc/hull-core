# Proposal

## Why

The six public Hull repositories (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate`) are aligned on the `hull-ref-5` shared runtime and the Node 22.23.5 / OpenSpec 2.3.0 baseline, yet they still lack GitHub Actions CI, automated GitHub Releases, and a user-facing product version command. Introducing deterministic release packaging, provenance attestations, `--hull-version`, and uniform repository hygiene from `hull-core` enables coordinated `v1.0.0` GitHub Releases across all six repositories without altering the local container build or `MAINTENANCE=1` security model.

## What Changes

- Add a per-repository `VERSION` file (`1.0.0`, single-line SemVer, excluded from `tests/test_reference_copy.py`, included in `setup/common.py` `MANIFEST`) and a `--hull-version` launcher option across Linux/WSL (`launcher/core.sh`), macOS (`launcher/macos/entry.py`), and Windows (`launcher/windows/core.ps1`) that runs without starting Podman, WSL, or the macOS Podman Machine.
- Add `.github` to `SHARED_DIRECTORIES` in `tests/test_alignment.py` (and `CLOSED_DIRECTORIES` in wrapper manifests) and propagate shared workflows and packaging via `hull-ref-6`:
  - `.github/workflows/ci.yml` running on pushes to `main` and pull requests (static checks, LF verification, ShellCheck, PSScriptAnalyzer, and host unit tests).
  - `.github/workflows/release.yml` triggered on `v*.*.*` annotated tags: validates `tag == v<VERSION>` and matching `CHANGELOG.md` entry, runs the static/unit gate, builds deterministic `.tar.gz` and `.zip` archives with LF line endings and `SHA256SUMS`, generates GitHub Build Provenance Attestations (`actions/attest-build-provenance`), and publishes the GitHub Release via `gh release create`.
  - `.github/scripts/package_release.py` assembling the release archive payload from `python3 -I -B setup/common.py --manifest` plus `<name>.ps1`, `launcher/windows/*.ps1`, `LICENSE`, `README.md`, `CHANGELOG.md`, and user-facing `docs/` guides while excluding `tests/`, `openspec/`, `tools/`, and `.github/`.
  - All external GitHub Actions pinned to full 40-character commit SHAs with least-privilege permissions.
- Update `docs/templates/README.md.tmpl` and `tools/render_docs.py` to document `--hull-version` and downloading verified release archives from GitHub Releases (keeping every rendered `README.md` within the 160-line check in `tests/test_render_docs.py`).
- Map `.github/`, `VERSION`, `CHANGELOG.md`, and the new shared release packaging tests in `tools/test-areas.json` so `tests/test_areas.py` stays complete.
- Complete coordinated `1.0.0` pre-release hygiene across all six repositories: propagate `hull-ref-6` with `tools/propagate.py`, add/consolidate `CHANGELOG.md` `[1.0.0]`, fix the MIT copyright holder in `hull-quartz/LICENSE` (`Yari Lucchini` -> `Yari Latini Corazzini`), and synchronize `docs/network-contract.md` parity tables.

## Capabilities

### New Capabilities
- `github-releases`: Per-repository `VERSION` tracking, deterministic release archive packaging, SHA-pinned GitHub Actions CI and release workflows with build provenance attestations, and coordinated release hygiene across the Hull family.

### Modified Capabilities
- `shared-launcher`: Add `--hull-version` handling and help documentation in `launcher/core.sh` before engine or setup checks.
- `macos-launcher`: Handle `--hull-version` natively in `launcher/macos/entry.py` without querying or starting the Podman Machine.
- `windows-launcher`: Handle `--hull-version` natively in `launcher/windows/core.ps1` without starting WSL or the Podman Machine.
- `container-setup`: Include `VERSION` in `setup/common.py` `MANIFEST` so Linux, macOS, and Windows protected installations preserve `--hull-version`.
- `reference-propagation`: Include `.github` in `SHARED_DIRECTORIES` so shared CI workflows and release packaging propagate via `hull-ref-N` tags while `VERSION` and `CHANGELOG.md` remain per-repository.
- `test-selection`: Map `.github/`, `VERSION`, `CHANGELOG.md`, and release packaging tests in `tools/test-areas.json`.

## Impact

- **Affected repositories**: `hull-core` (central change + `hull-ref-6`) and the five wrapper repositories (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) via `tools/propagate.py` adoption and per-repo release hygiene.
- **Out of scope / non-goals**: Publishing container images to GHCR (container images remain built locally under explicit `<PREFIX>_MAINTENANCE=1`), releasing the eight standalone `*-toolchain` repositories, and replacing internal `hull-ref-N` propagation tags with SemVer product tags.
