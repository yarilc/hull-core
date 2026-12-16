# Proposal

## Why

`hull-core` `main` at `cc8302d` is pushed and its CI is green. Since `hull-ref-17` (`6d60f4a`), `hull-core` completed all three changes of the four-class storage program:

- `storage-classes-foundation`: separates session storage into `persistent` (host), `cache` (native Linux guest, isolated per canonical project and state scope at `/hull-cache` / `HULL_CACHE_DIR`), `scratch` (native Linux guest, per-session and crash-reconciled at `/hull-scratch` / `HULL_SCRATCH_DIR` and ephemeral `/hull-home`), and bounded `memory` `tmpfs` (`/tmp` 128 MiB, `/var/tmp` 64 MiB, `/run` 32 MiB); adds declarative `native.cache_dirs` and `native.scratch_dirs` with depth-ordered mounting, isolated-mode `.cache`/`.npm` guest overlays, centralized read-only `<P>_AGENTS_DIR=1`, stricter Schema-3 `toolchain-state` (`.cache/` excluded), and `qualify.py`/`setup.py` fixes;
- `trusted-mirror-cache`: backs the egress proxy cache on native Linux guest storage (`~/.cache/hull/mirror/`, mounted exclusively inside the proxy container at `/cache`, read-only under `<P>_READONLY_STATE=1`);
- `guest-storage-hygiene`: adds `--hull-cache list|prune` (`setup/cache.py`), pure-Bash `0600` launcher-only metadata outside container mounts (`hull/projects/<hash>/.project` and `hull/scratch/session.<token>/cache-ref`), and coordinated `.gc.lock` mirror cache pruning.

All six sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) are clean on `main` and still pin `hull-ref-17`. Until `hull-core` updates the shared family reserved-path table for the wrapper storage migrations, cuts `hull-ref-18`, and propagates the release with per-wrapper migrations, the six wrappers continue incurring slow host-share I/O (notably `hull-opal`'s `.local/share/acli` plugin runtime and `hull-slate`'s `.cache/opencode`), large `512 MiB` `tmpfs` RAM allocations, inconsistent `.agents` hooks, and `hull-quartz`'s host `.gitconfig` opt-in.

## What Changes

- **Pre-tag `hull-core` preparation (on `release-hull-ref-18` before tagging `hull-ref-18`):**
  - Update `setup/family-paths.json` to the migrated four-class storage inventory:
    - `hull-opal`: move `.local/share/acli` from `shared_dirs` to `cache_dirs`, remove `.agents` from `agent_mounts`;
    - `hull-quartz`: empty `shared_dirs` (remove `.agents`) and `agent_mounts` (remove `.npm` and `.gitconfig`);
    - `hull-slate`: move `.cache/opencode` from `shared_dirs` to `cache_dirs`, add `.local/share/opencode/log` to `scratch_dirs`, remove `.agents` from `agent_mounts`.
  - Update `tests/test_alignment.py` with `hull-ref-17`-gated `ADOPTION_PENDING` entries for the `hull-opal`, `hull-quartz`, and `hull-slate` storage migrations so `FamilyTableAlignment` passes before, during, and after staggered wrapper adoption and fails closed once any wrapper moves off `hull-ref-17` without completing its migration; update `test_opal_paths_conflict_from_another_wrapper()` for the migrated `hull-opal` table entry.
  - Extend `tools/propagate.py` (`migration_notes()`) and `tests/test_propagate.py` to detect leftover wrapper `.agents`, `.gitconfig`, and `tmpfs:.../.npm` mounts or `shared_dirs: [".agents"]` during adoption, and document the migration steps in `docs/propagation.md`.
- **Reference release (`hull-ref-18`):**
  - Run the checks selected by `python3 -I tools/select-tests.py --tag hull-ref-17`, Python 3.9 compilation, `bash tools/powershell.sh .`, static checks, and the CI-equivalent release packaging dry-run.
  - Record `## Release \`hull-ref-18\` (2026-12-15)` in `docs/validation.md` (citing the verified real macOS and Windows smoke tests and green GitHub CI from Changes 1–3 alongside session results) and update `hull-core`'s parity cell in `docs/network-contract.md` to `hull-ref-18`.
  - Merge `release-hull-ref-18` into `main` with `--no-ff`, verify all six propagation dry runs against the merge commit, and create the annotated tag `hull-ref-18`.
- **Propagation and four-class storage migration across all six wrappers (`adopt-hull-ref-18`):**
  - Propagate all 34 modified and 4 added shared files (`setup/cache.py`, `tests/test_cache.py`, fixture `help/cache.txt`) plus rendered `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md`, and `help/{main,cache}.txt` via `tools/propagate.py ../<wrapper> hull-ref-17 hull-ref-18 --apply`.
  - **All six wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`):**
    - Declare explicit `AGENT_CACHE_DIRS=()` and `AGENT_SCRATCH_DIRS=()` (or populated arrays) in `agent/launcher.sh`.
    - Update `docs/setup.md` SELinux labeling documentation to match `hull-core` (covering toolchain state, guest project/mirror cache roots, private `:Z` scratch mounts, and host-sandbox exclusions).
    - Update wrapper-owned runtime tests and smoke scripts (`tests/test_runtime.py`, `tests/image-smoke.sh`) for the new `128 MiB`/`64 MiB`/`32 MiB` `tmpfs` caps and non-`tmpfs` native guest-scratch `/hull-home`.
    - Archive a wrapper-local `adopt-hull-ref-18` OpenSpec change syncing all affected specs present in each wrapper (plus new `storage-classes`, `guest-cache-management`, `toolchain-state`, and `wrapper-help` specs where applicable or updating existing wrapper capabilities), re-render docs/help with `tools/render_docs.py --target ../<wrapper> --tag hull-ref-18`, run the session checklist, `legacy-names.py`, `test_wrapper.py`, and CI-equivalent release packaging dry-run, record results in `docs/validation.md`, and merge into local `main`.
  - **`hull-opal` (Rovo Dev) specific migration:**
    - **BREAKING (storage location):** Move `.local/share/acli` from host `native.shared_dirs` to native Linux guest `native.cache_dirs` (`{"path": ".local/share/acli", "exec": true}`, `AGENT_CACHE_DIRS=(.local/share/acli:exec)`) to eliminate host-share I/O bottlenecks on Podman Machine while keeping per-project/state-scope isolation.
    - Remove the wrapper-local `HULL_OPAL_AGENTS_DIR` hook from `agent/launcher.sh` and duplicate help lines from `agent/help.txt` so centralized read-only `HULL_OPAL_AGENTS_DIR=1` (`launcher/core.sh`) handles global skills without mount-target collisions.
    - Update `docs/rovo-dev.md`, `docs/setup.md`, `tests/test_wrapper.py`, `tests/test_runtime.py`, and `openspec/specs/rovo-dev-wrapper/spec.md`.
  - **`hull-slate` (OpenCode) specific migration:**
    - **BREAKING (storage location):** Move `.cache/opencode` from host `native.shared_dirs` to native Linux guest `native.cache_dirs` (`{"path": ".cache/opencode", "exec": true}`, `AGENT_CACHE_DIRS=(.cache/opencode:exec)`) and add `.local/share/opencode/log` to `native.scratch_dirs` (`AGENT_SCRATCH_DIRS=(.local/share/opencode/log)`), retaining `exec_tmp: true`.
    - Remove the wrapper-local `HULL_SLATE_AGENTS_DIR` hook from `agent/launcher.sh` and duplicate help lines from `agent/help.txt` (retaining `HULL_SLATE_SYSTEM_CONFIG` for `/etc/opencode:ro`).
    - Update `docs/opencode.md`, `docs/setup.md`, `tests/test_wrapper.py`, `tests/test_runtime.py`, `tests/image-smoke.sh`, and `openspec/specs/shared-launcher/spec.md`.
  - **`hull-quartz` (Pi) specific migration:**
    - **BREAKING (security & storage hardening):** Remove `.agents` from `native.shared_dirs` (switching to centralized read-only opt-in `HULL_QUARTZ_AGENTS_DIR=1`); remove `HULL_QUARTZ_GITCONFIG` and all host `~/.gitconfig` mounting (real host `.gitconfig` is never exposed; project `.git/config` stays in the workspace); remove `HULL_QUARTZ_NPM_CACHE_SIZE` and the `/hull-home/.npm` `tmpfs` mount (shared mode uses guest-scratch `/hull-home`; isolated mode uses core's guest-cache `/hull-home/.npm` overlay).
    - Update `agent/profile.json`, `agent/launcher.sh`, `agent/help.txt`, `agent/readme-notes.md`, `docs/setup.md`, `tests/test_wrapper.py`, `tests/test_runtime.py`, and `openspec/specs/{container-launcher,shared-launcher}/spec.md`.
  - **`hull-cobalt` (Antigravity) specific doc/test alignment:**
    - Keep `exec_tmp: true` (required by `agy` native components), update `docs/antigravity.md` (`512 MiB` ephemeral home -> native Linux guest scratch) and `tests/test_runtime.py`.
- **Family parity synchronization:** Synchronize identical seven-row parity tables in `docs/network-contract.md` across `hull-core` and all six wrappers (`Synchronize family parity for hull-ref-18`).
- **Local only (no push):** No product `VERSION`, `CHANGELOG.md`, `release-smoke.json`, `vX.Y.Z` tag, or `git push` changes; those remain operator-controlled after review.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-release-adoption`: Add wrapper migration requirements for adopting the four-class storage release (`hull-opal` executable guest cache for `.local/share/acli`, `hull-slate` executable guest cache for `.cache/opencode` and guest scratch for `.local/share/opencode/log`, `hull-quartz` removal of writable `.agents`, host `.gitconfig`, and `/hull-home/.npm` `tmpfs`, and centralized read-only `<P>_AGENTS_DIR=1` across all six wrappers).
- `toolchain-state`: Update `Family reserved-path table` requirements to reflect the migrated four-class wrapper paths in `setup/family-paths.json` and `hull-ref-17`-gated `ADOPTION_PENDING` transition checks until each sibling adopts `hull-ref-18`.

## Impact

- **`hull-core`:** `setup/family-paths.json`, `tests/test_alignment.py`, `tools/propagate.py`, `tests/test_propagate.py`, `docs/propagation.md`, `docs/validation.md`, `docs/network-contract.md`, `openspec/specs/{reference-release-adoption,toolchain-state}/spec.md`, and local annotated tag `hull-ref-18`.
- **Shared files copied byte-for-byte to all six wrappers:** 34 modified files (`launcher/`, `network/`, `setup/`, shared `tests/` & fixtures) and 4 added files (`setup/cache.py`, `tests/test_cache.py`, `tests/fixtures/{agent,shell-agent}/help/cache.txt`).
- **Per-wrapper rendered outputs:** `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md`, `help/main.txt`, `help/cache.txt`.
- **Per-wrapper owned code, docs, tests, and specs:** `agent/profile.json`, `agent/launcher.sh`, `agent/help.txt`, `agent/readme-notes.md`, `docs/setup.md`, wrapper guides (`docs/rovo-dev.md`, `docs/opencode.md`, `docs/antigravity.md`), `tests/test_wrapper.py`, `tests/test_runtime.py`, `tests/image-smoke.sh`, `tests/test_reference_copy.py`, `docs/network-contract.md`, `docs/validation.md`, and archived `adopt-hull-ref-18` changes in all six wrappers.
- **Out of scope:** Language toolchain kit recipes (`go`, `jvm`, `node`, `python`, `rust` — Change 5), product release tagging (`vX.Y.Z`), and remote `git push` / WSL / native Linux host follow-up runs.
