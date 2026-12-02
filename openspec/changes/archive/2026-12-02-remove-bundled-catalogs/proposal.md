# Proposal

## Why

The bundled `setup/toolchain-catalog/` and `setup/mirror-catalog/` directories in `sandbox-container` duplicate recipes and mirror profiles that have now been extracted into standalone, versioned, dual-architecture (`x86_64` and `aarch64`) toolchain kit repositories (`go-toolchain`, `jvm-toolchain`, `python-toolchain`, `rust-toolchain`, `node-toolchain`, `rocky9-systemd-toolchain`, `al2023-systemd-toolchain`, `ubuntu-24.04-systemd-toolchain`, `docgen-toolchain`). Keeping bundled catalogs inside the shared sandbox runtime couples language/OS release pin updates to `sandbox-container` releases and forces every sibling agent wrapper to propagate unrelated toolchain pin churn.

## What Changes

- **BREAKING**: Remove `setup/toolchain-catalog/` (all 7 bundled toolchain recipes) and `setup/mirror-catalog/` (all 6 bundled mirror profiles) from `sandbox-container`, and remove `TOOLCHAIN_CATALOG` and `MIRROR_CATALOG` from `setup/common.py`'s `MANIFEST`.
- **BREAKING**: Remove bundled catalog lookup and catalog listing from `setup/toolchains.py` and `setup/mirrors.py`. `--container-toolchain add <recipe.json>` and `--container-mirror add <profile.json>` treat every argument strictly as a recipe or profile file path, with no special handling for removed bare catalog names.
- Remove the unused `catalog` parameter from `network/mirror_policy.py` (`prefix_config`, `upstream`, `profile`) and update CLI usage/help text in `launcher/core.sh`, `setup/toolchains.py`, and `setup/mirrors.py`.
- Update `tools/propagate.py` so deleting removed shared files also prunes empty parent directories left behind inside the target checkout (such as `setup/toolchain-catalog/` and `setup/mirror-catalog/` when sibling wrappers adopt the resulting reference tag).
- Update reference validation scripts (`tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tools/windows-validate.ps1`) and tests (`tests/test_toolchains.py`, `tests/test_mirror_profiles.py`, `tests/test_launcher.py`, `tests/test_mirror_validate.py`, `tests/test_network_runtime.py`, `tests/test_propagate.py`, `tests/run-runtime.sh`) to use self-contained temporary fixtures rather than bundled catalogs, and remove the catalog-only `SANDBOX_TOOLCHAIN_EXAMPLES` runtime test.
- Update current-state documentation (`README.md`, `docs/setup.md`) to replace bundled catalog commands and pin tables with file-based operator workflows and an index of the 9 standalone toolchain repositories, leaving historical validation and parity records intact.

## Capabilities

### New Capabilities
<!-- None; all changes modify or remove requirements of existing capabilities. -->

### Modified Capabilities
- `toolchain-library`: Remove the `Release catalog of reviewed recipes` requirement; narrow `--container-toolchain add` to recipe file paths (`<recipe.json>`) and `list` to installed toolchains only; remove catalog exceptions from recipe location checks and archive-download scenario wording.
- `dependency-mirror`: Remove the release catalog requirement and catalog lookup from `Operator-managed mirror library` and `RPM repositories with retained signature checks`; narrow `--container-mirror add` to profile file paths (`<profile.json>`) and `list` to installed profiles only.
- `container-setup`: Update `Mode-specific image and guard preparation` so mirror and provider setup prepares the matching protected mirror modules instead of a bundled mirror catalog.
- `mirror-validation`: Update `Static build-context preflight` and `Host mirror library CLI validation without operator side effects` to drop bundled `setup/mirror-catalog/` checks and install/verify self-contained temporary RPM and multi-ecosystem profile files without disturbing operator-installed profiles.
- `reference-propagation`: Extend `Exact propagation within the adopted scope` so applying file removals also prunes empty parent directories left inside the target checkout.

## Impact

- **Shared files (triggers a new `sandbox-ref-N` tag for sibling wrapper propagation):**
  - Removed: `setup/toolchain-catalog/*.json` (7 files), `setup/mirror-catalog/*.json` (6 files).
  - Modified: `setup/common.py`, `setup/toolchains.py`, `setup/mirrors.py`, `network/mirror_policy.py`, `launcher/core.sh`, `tests/test_toolchains.py`, `tests/test_mirror_profiles.py`, `tests/test_launcher.py`.
- **Reference-only files:** `tools/propagate.py`, `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tools/windows-validate.ps1`, `tests/test_propagate.py`, `tests/test_mirror_validate.py`, `tests/test_network_runtime.py`, `tests/run-runtime.sh`, `README.md`, `docs/setup.md`.
- **Qualification & release artifacts:** Because `setup/toolchains.py`, `setup/mirrors.py`, `network/mirror_policy.py`, and `launcher/core.sh` belong to `SHARED_CODE` in `network/qualification_records.py`, operators refreshing to the new release will re-qualify and rebuild the proxy image as part of normal `--container-setup` / `--container-install` refresh; `MANIFEST` shrinks cleanly across Linux, Windows (`setup/common.py --manifest`), and macOS (`launcher/macos/entry.py` / `guest.py`).
- **Standalone toolchain repositories:** Verified zero callers of `toolchains.catalog()`, `mirrors.CATALOG`, or `mirror_policy.profile(..., catalog=...)` across all 9 standalone toolchain repositories; all 9 already operate purely on file paths (`--container-toolchain add <recipe.json>` and `--container-mirror add <profile.json>`).
- **Sibling wrappers (`claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`):** Out of scope for this change's edits; after this change closes and is tagged (`sandbox-ref-49`), each wrapper adopts `sandbox-ref-49` from `sandbox-ref-38` in a dedicated follow-up propagation pass using `tools/propagate.py`, removing their bundled catalog files and empty catalog directories alongside `sandbox-ref-39`..`sandbox-ref-48`.
