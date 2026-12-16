# Design

## Context

See `proposal.md` for motivation and scope.

**State on 2026-12-15:**

- `hull-core` `main` is `cc8302d90832f306294ecce0a8337dee142ca5f2`, aligned with `origin/main` (hosted GitHub CI green across all jobs including ShellCheck, PSScriptAnalyzer, Windows shim tests, and Host unit tests). The previous reference tag is `hull-ref-17` (`6d60f4a00e3019c4aaf42402f7404573306268f3`).
- All six sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) are clean on `main`, pinned to `hull-ref-17` (`6d60f4a00e3019c4aaf42402f7404573306268f3`), with no active OpenSpec changes.
- All six wrappers now carry full `docs/setup.md` guides and OpenSpec capability sets (including `hull-opal`, whose `2026-12-14-align-opal-docs-and-specs` aligned its specs and setup guide after `hull-ref-17`).
- Dry runs of `python3 -I tools/propagate.py ../<wrapper> hull-ref-17 HEAD` exit 0 for all six wrappers and report:
  - **34 modified shared files:** `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `network/control.py`, `network/mirror.py`, `network/mirror_cache.py`, `network/proxy.py`, `network/qualification_records.py`, `network/qualify.py`, `network/session.py`, `setup/common.py`, `setup/family-paths.json`, `setup/launch.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/fake_podman.py`, `tests/fixtures/{agent,shell-agent}/{help/main.txt,launcher.sh}`, `tests/test_{agent_profile,alignment,dependency_mirror,launcher,macos_launcher,network_policy,qualification,session,setup,toolchains,windows_bootstrap}.py`, `tests/windows/shim_tests.ps1`.
  - **4 added shared files:** `setup/cache.py`, `tests/test_cache.py`, `tests/fixtures/agent/help/cache.txt`, `tests/fixtures/shell-agent/help/cache.txt`.
  - **0 removed, 0 not adopted.**
  - **Rendered docs & help:** `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md`, `help/main.txt`, `help/cache.txt`.
  - **Reference changes in range:** `storage-classes-foundation`, `trusted-mirror-cache`, `guest-storage-hygiene`, and `release-hull-ref-17`.
  - **`review:` lines:** Checked across all six wrappers; all `tests/test_network_runtime.py` fixtures already read `qualification_records.SHARED_CODE` (or `code_files(profile)`), which automatically includes `setup/cache.py`.
- `python3 -I tools/select-tests.py --tag hull-ref-17` selects all 10 runner modes, unit tests (`tools/parallel_tests.py`), ShellCheck, `bash tools/powershell.sh .`, Python 3.9 compilation across 34 changed Python files, static checks (`git diff --check`, `render_docs.py --check`, `legacy-names.py`, `package_release.py --report-smoke`, `actionlint`), and strict validation of all 12 modified/added specs in `hull-core`.

**Critical alignment constraint discovered during inspection:**

- `setup/family-paths.json` is a shared file validated by `tests/test_alignment.py:FamilyTableAlignment` against every sibling checkout present beside the repository. Because `hull-opal`, `hull-quartz`, and `hull-slate` change their `shared_dirs`, `cache_dirs`, `scratch_dirs`, and `agent_mounts` when adopting `hull-ref-18`, `setup/family-paths.json` and `tests/test_alignment.py` MUST be updated in `hull-core` **before** tagging `hull-ref-18`, with `hull-ref-17`-gated `ADOPTION_PENDING` exceptions so staggered adoption never breaks `FamilyTableAlignment`.
- `launcher/core.sh` enforces unique container mount targets (`sort_mounts_by_depth` fails closed on duplicate destinations). Therefore:
  - `hull-opal` and `hull-slate` MUST remove their custom `agent_mounts` `.agents` hooks on the same adoption branch so `<P>_AGENTS_DIR=1` does not double-mount `/hull-home/.agents`;
  - `hull-quartz` MUST remove its `agent_mounts` `tmpfs:$home/.npm:...` hook on the same adoption branch so isolated mode's core `/hull-home/.npm` guest cache overlay does not collide.

## Goals / Non-Goals

**Goals:**

- Update `setup/family-paths.json`, `tests/test_alignment.py`, `tools/propagate.py`, `tests/test_propagate.py`, and `docs/propagation.md` in `hull-core` prior to tagging `hull-ref-18`.
- Cut one annotated reference tag `hull-ref-18` on `hull-core` `main` with full working-session verification, Python 3.9 compilation, PowerShell/PSScriptAnalyzer checks, and a passing release packaging dry-run.
- Propagate `hull-ref-18` to all six sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) and complete every wrapper's four-class storage migration, `docs/setup.md` + wrapper guide updates, wrapper test updates (`test_wrapper.py`, `test_runtime.py`, `image-smoke.sh`), OpenSpec spec sync (`adopt-hull-ref-18`), re-rendered docs/help, and release archive dry-runs.
- Synchronize byte-identical seven-row family parity tables across all seven repositories locally.

**Non-Goals:**

- Modifying `network/guard.c`, `network/guard_landlock.h`, `network/guard_seccomp.h`, or core four-class storage launcher semantics (already verified on CI, macOS, and Windows).
- Updating the 5 language toolchain kit repositories (`go`, `jvm`, `node`, `python`, `rust` — deferred to Change 5).
- Updating product `VERSION`, `CHANGELOG.md`, `release-smoke.json`, cutting `vX.Y.Z` product tags, or running `git push` / WSL / native Linux host follow-up checks.

## Decisions

### D1. Pre-tag `setup/family-paths.json` and `hull-ref-17`-gated `ADOPTION_PENDING` in `hull-core`

Before merging `release-hull-ref-18` and tagging `hull-ref-18`, commit the target family path inventory in `hull-core`:

```json
{
  "schema": 1,
  "products": {
    "hull-core": {"config": ".config/hull-core", "shared_dirs": [], "cache_dirs": [], "scratch_dirs": [], "agent_mounts": []},
    "hull-amber": {"config": ".claude", "shared_dirs": [], "cache_dirs": [], "scratch_dirs": [], "agent_mounts": []},
    "hull-cobalt": {"config": ".gemini", "shared_dirs": [], "cache_dirs": [], "scratch_dirs": [], "agent_mounts": []},
    "hull-jade": {"config": ".codex", "shared_dirs": [], "cache_dirs": [], "scratch_dirs": [], "agent_mounts": []},
    "hull-opal": {"config": ".rovodev", "shared_dirs": [".config/acli"], "cache_dirs": [".local/share/acli"], "scratch_dirs": [], "agent_mounts": []},
    "hull-quartz": {"config": ".pi", "shared_dirs": [], "cache_dirs": [], "scratch_dirs": [], "agent_mounts": []},
    "hull-slate": {"config": ".config/opencode",
                   "shared_dirs": [".local/share/opencode", ".local/state/opencode"],
                   "cache_dirs": [".cache/opencode"], "scratch_dirs": [".local/share/opencode/log"],
                   "agent_mounts": []}
  }
}
```

In `tests/test_alignment.py`:
- Generalize `amber_on_legacy_pin(root)` to `product_on_legacy_pin(root, product, pin)` and map each `ADOPTION_PENDING` entry to its required legacy pin (`'hull-ref-12'` for `AMBER_OPEN_SPEC`; `'hull-ref-17'` for the 10 transition entries of `hull-opal`, `hull-quartz`, and `hull-slate`, using split string literals so `test_shared_components_contain_no_sibling_identifiers` passes cleanly):
  - `hull-opal`: `('shared_dirs', '.local/share/acli')`, `('cache_dirs', '.local/share/acli')`, `('agent_mounts', '.agents')`;
  - `hull-quartz`: `('shared_dirs', '.agents')`, `('agent_mounts', '.npm')`, `('agent_mounts', '.gitconfig')`;
  - `hull-slate`: `('shared_dirs', '.cache/opencode')`, `('cache_dirs', '.cache/opencode')`, `('scratch_dirs', '.local/share/opencode/log')`, `('agent_mounts', '.agents')`.
- Update `test_opal_paths_conflict_from_another_wrapper()` to assert `hull-opal`'s new table entry (`shared_dirs: ['.config/acli']`, `cache_dirs: ['.local/share/acli']`, `scratch_dirs: []`, `agent_mounts: []`) and verify `toolchains.state_conflicts()` rejects overlaps against `.rovodev`, `.config/acli`, `.local/share/acli` (owner: `a guest cache directory of hull-opal`), and `.agents` (fixed reserved state).
- Add a unit test in `FamilyTableAlignment` verifying that the `hull-ref-17`-gated exceptions suppress differences only while a sibling pins `hull-ref-17` and fail immediately once its manifest moves to `hull-ref-18`.

**Alternative considered:** Leaving `setup/family-paths.json` unchanged in `hull-ref-18` and updating it later in a `hull-ref-19`. Rejected because `FamilyTableAlignment` runs inside every wrapper during `adopt-hull-ref-18` and would immediately fail on `hull-opal`, `hull-quartz`, and `hull-slate`.

### D2. Detect leftover wrapper storage hooks in `tools/propagate.py` (`migration_notes()`)

Extend `tools/propagate.py:migration_notes(target)` (reference-only, never copied) with generic checks that emit actionable `migration:` lines while a wrapper still has unmigrated storage constructs:
- `agent/profile.json` lists `.agents` in `native.shared_dirs`;
- `agent/launcher.sh` defines `agent_mount_specs` lines mounting `/.agents`, `/.gitconfig`, or `tmpfs:*/.npm`.

Update `tests/test_propagate.py` to test these migration notes and add a `"First adoption after storage-classes-foundation, trusted-mirror-cache and guest-storage-hygiene"` section to `docs/propagation.md`. Every wrapper adoption must finish with `migration_notes()` returning `[]`.

**Alternative considered:** Performing wrapper migrations manually without tool checks. Rejected because silent leftover `agent_mounts` hooks cause launch-time duplicate-mount errors in `launcher/core.sh` and `migration_notes()` provides an automated gate.

### D3. Per-wrapper four-class storage migration matrix

| Wrapper | `agent/profile.json` & `agent/launcher.sh` | `agent/help.txt` & wrapper docs | Wrapper tests (`test_wrapper.py`, `test_runtime.py`, `image-smoke.sh`) |
| --- | --- | --- | --- |
| `hull-amber` | Add `AGENT_CACHE_DIRS=()`, `AGENT_SCRATCH_DIRS=()`. | Update `docs/setup.md` SELinux paragraph. | `test_runtime.py`: `/tmp` `128<<20`, `/var/tmp` `64<<20`, `/run` `32<<20`. |
| `hull-cobalt` | Keep `exec_tmp: true`; add `AGENT_CACHE_DIRS=()`, `AGENT_SCRATCH_DIRS=()`. | Update `docs/antigravity.md` (`512 MiB` ephemeral home -> guest scratch) and `docs/setup.md` SELinux paragraph. | `test_runtime.py`: `/tmp` `128 MiB`, `/var/tmp` `64 MiB`, `/run` `32 MiB`; `/hull-home` native guest scratch (non-`tmpfs`, executable). |
| `hull-jade` | Add `AGENT_CACHE_DIRS=()`, `AGENT_SCRATCH_DIRS=()`. | Update `docs/setup.md` SELinux paragraph. | `test_runtime.py`: `/tmp` `128<<20`, `/var/tmp` `64<<20`, `/run` `32<<20`; `/hull-home` native guest scratch (non-`tmpfs`, `noexec`). |
| `hull-opal` | `shared_dirs: [".config/acli"]`, `cache_dirs: [{"path": ".local/share/acli", "exec": true}]`, `AGENT_SHARED_DIRS=(.config/acli)`, `AGENT_CACHE_DIRS=(.local/share/acli:exec)`, `AGENT_SCRATCH_DIRS=()`. Remove `rovodev_agents_dir`, `rovodev_opt_in`, `agent_validate`, `agent_mounts`. | Remove `HULL_OPAL_AGENTS_DIR` lines from `agent/help.txt`. Update `docs/rovo-dev.md` and `docs/setup.md` (`.local/share/acli` on guest cache, centralized `.agents`, SELinux paragraph). | `test_wrapper.py`: update `shared_dirs`/`cache_dirs` assertions, help ordering (`HULL_OPAL_AGENTS_DIR` now in core section), and `:ro,nosuid,nodev` mount assertion. `test_runtime.py`: verify `.local/share/acli` is on guest project cache (not host `~/.local/share/acli`) and executable/warm across sessions. |
| `hull-quartz` | `shared_dirs: []`, drop `private_shared_dirs` (`AGENT_PRIVATE_SHARED_DIRS=0`), `AGENT_SHARED_DIRS=()`, `AGENT_CACHE_DIRS=()`, `AGENT_SCRATCH_DIRS=()`. Remove `pi_gitconfig`, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE`, and `agent_mounts()`. | Remove `HULL_QUARTZ_GITCONFIG` and `HULL_QUARTZ_NPM_CACHE_SIZE` from `agent/help.txt`. Update `agent/readme-notes.md` and `docs/setup.md` (opt-in read-only `HULL_QUARTZ_AGENTS_DIR=1`, drop `HULL_QUARTZ_NPM_CACHE_SIZE`, SELinux paragraph). | `test_wrapper.py`: replace gitconfig/npm-tmpfs tests with checks that host `~/.gitconfig` is never mounted (even if `HULL_QUARTZ_GITCONFIG=1`), centralized `HULL_QUARTZ_AGENTS_DIR=1` mounts `:ro,nosuid,nodev`, and isolated mode overlays `/hull-home/.npm` on guest cache. `test_runtime.py`: update `tmpfs` sizes (`128`/`64`/`32`), non-`tmpfs` `/hull-home`, `.gitconfig` absent even with opt-in env, `.agents` opt-in RO. |
| `hull-slate` | `shared_dirs: [".local/share/opencode", ".local/state/opencode"]`, `cache_dirs: [{"path": ".cache/opencode", "exec": true}]`, `scratch_dirs: [".local/share/opencode/log"]`, `AGENT_SHARED_DIRS=(.local/share/opencode .local/state/opencode)`, `AGENT_CACHE_DIRS=(.cache/opencode:exec)`, `AGENT_SCRATCH_DIRS=(.local/share/opencode/log)`. Keep `exec_tmp: true` and `HULL_SLATE_SYSTEM_CONFIG` (`/etc/opencode:ro`); remove `opencode_agents_dir` / `HULL_SLATE_AGENTS_DIR` hook. | Remove `HULL_SLATE_AGENTS_DIR` from `agent/help.txt`. Update `docs/opencode.md` (guest-cache `.cache/opencode`, guest-scratch `.local/share/opencode/log`, guest-scratch `/hull-home`, centralized `HULL_SLATE_AGENTS_DIR=1`, updated `READONLY_STATE=1` note) and `docs/setup.md` SELinux paragraph. | `test_wrapper.py`: update layout assertions (`.cache/opencode` on guest cache, `.local/share/opencode/log` on guest scratch, `/hull-home` guest scratch bind instead of 512m tmpfs, `/tmp` `128m`, `:ro,nosuid,nodev` `.agents`). `test_runtime.py`: verify `.cache/opencode` is on guest cache, `.local/share/opencode/log` is ephemeral scratch. `image-smoke.sh`: `/tmp` `131072`, `/var/tmp` `65536`. |

After editing `agent/profile.json`, `agent/help.txt`, and `agent/readme-notes.md` in any wrapper, rerun `python3 -I ../hull-core/tools/render_docs.py --target ../<wrapper> --tag hull-ref-18` so `docs/security.md` (which renders `profile.cache_dirs` and `profile.scratch_dirs` automatically!) and `help/main.txt` match the migrated profile and pass `--check`.

### D4. Wrapper OpenSpec adoption changes (`adopt-hull-ref-18`) across all six wrappers

Every wrapper carries its own `openspec/specs/` directory. On each wrapper's `adopt-hull-ref-18` branch, create, strictly validate (`openspec validate adopt-hull-ref-18 --strict`), and archive with spec sync an `adopt-hull-ref-18` change covering:
- **Shared capability deltas present in each wrapper** (tailored to each wrapper's name/prefix from `hull-core`'s archived `storage-classes-foundation`, `trusted-mirror-cache`, and `guest-storage-hygiene` deltas): `container-isolation`, `container-setup`, `dependency-mirror`, `macos-launcher`, `network-egress`, `shared-launcher`, `windows-launcher`, plus `persistent-state` (present in `hull-amber`), AND introducing the new shared capabilities `storage-classes` and `guest-cache-management` so every wrapper's spec set reflects `/hull-cache`, `/hull-scratch`, `<P>_AGENTS_DIR=1`, trusted mirror cache, and `--hull-cache`.
- **Wrapper-specific spec updates**:
  - `hull-opal`: update `rovo-dev-wrapper` (`Private Rovo Dev state` moves `.local/share/acli` to executable native Linux guest cache; `Static rendered management help` covers `--hull-cache` and centralized `HULL_OPAL_AGENTS_DIR=1`).
  - `hull-quartz`: update `container-launcher` (`Retained runtime and secret controls` and `Common variable names` remove `HULL_QUARTZ_GITCONFIG` and bounded npm `tmpfs` and reflect `HULL_QUARTZ_AGENTS_DIR`) and `shared-launcher` (`Pi agent launcher part` drops `agent_mounts` and removed variables; remove `Pi npm cache from the agent part`).
  - `hull-slate`: update `shared-launcher` (`OpenCode agent launcher part` reflects centralized `HULL_SLATE_AGENTS_DIR`, `cache_dirs`, `scratch_dirs`, and `HULL_SLATE_SYSTEM_CONFIG`).

### D5. Verification strategy (parallel Gemini Hydrogen sub-agents + clean packaging dry-runs)

- **Reference (`hull-core`) before tagging `hull-ref-18`:**
  - Execute tests via parallel Gemini Hydrogen (`flash`) sub-agents using local Podman images (`localhost/docgen:1.0.0` for Python 3.12, `localhost/al2023-systemd:1.0.0` for Python 3.9 compilation & targeted tests, `bash tools/powershell.sh .` with `localhost/powershell:1.0.0` for PSScriptAnalyzer + 78 Windows shim tests, and host Python with private `0700` `HULL_TEST_TMPDIR` for `test_alignment`, `test_propagate`, `test_render_docs`, `test_areas`, `legacy-names.py`, `render_docs.py --check`, `openspec validate --strict`, and `package_release.py` dry-run).
  - Cite the verified real macOS (`31/0/1`) and Windows (`34/0/0`) smoke tests and green GitHub CI (`cc8302d`) in `docs/validation.md` under `## Release \`hull-ref-18\` (2026-12-15)` and list unavailable checks (runner modes requiring missing images, remote `git ls-remote`, WSL/native Linux `--full` runs) transparently as pending follow-up.
- **Six wrappers during adoption:**
  - Run each wrapper's host unit triad (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`), wrapper-specific unit suite (`tests.test_wrapper` and `tests.test_setup_wrapper` in `docgen:1.0.0` + `bash -n agent/launcher.sh`), `legacy-names.py`, tagged `render_docs.py --check --target ../<wrapper> --tag hull-ref-18`, `git diff --check`, and CI-equivalent release packaging dry-run (`--source-repository yarilc/<wrapper>`, `--source-revision <commit>`, `sha256sum -c`, `--verify-archives`) in parallel Gemini Hydrogen (`flash`) sub-agents.
  - Probe runner modes (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) serially and record actual pass or unavailability reason accurately in each wrapper's `docs/validation.md`.
- **Parity synchronization:**
  - After merging all six `adopt-hull-ref-18` branches into each wrapper's local `main`, synchronize the identical seven-row parity table in `docs/network-contract.md` across all seven repositories (verified by identical SHA-256 of extracted tables) and verify `FamilyTableAlignment` passes with zero differences and zero pending exceptions in `hull-core` and all six wrappers.

## Risks / Trade-offs

- **[`FamilyTableAlignment` fails mid-rollout while some wrappers are on `hull-ref-17` and others on `hull-ref-18`]** → `ADOPTION_PENDING` entries in `tests/test_alignment.py` are strictly keyed per product on `REFERENCE_TAG == 'hull-ref-17'`, so every repository passes at every intermediate point and fails closed once a wrapper moves to `hull-ref-18` without finishing its migration.
- **[Duplicate mount target failures at runtime in `hull-opal`, `hull-slate`, or `hull-quartz`]** → Explicitly remove per-wrapper `.agents` hooks (`hull-opal`, `hull-slate`) and `.npm` `tmpfs` (`hull-quartz`), enforce detection via `tools/propagate.py:migration_notes()`, and verify via `tests/test_wrapper.py` (covering both shared and isolated state modes plus `<P>_AGENTS_DIR=1`).
- **[Stale rendered docs/help if wrapper `profile.json` or `agent/help.txt` is edited after `propagate.py --apply`]** → Always rerun `tools/render_docs.py --target ../<wrapper> --tag hull-ref-18` after wrapper-owned profile/help/notes edits and gate completion on `--check` exiting 0.
- **[Breaking storage migration for existing `hull-opal`, `hull-slate`, and `hull-quartz` users]** → Document clearly in wrapper guides (`docs/rovo-dev.md`, `docs/opencode.md`, `docs/setup.md`, `agent/readme-notes.md`): `hull-opal` re-downloads its plugin runtime cleanly into native guest cache on first run (and keeps `.rovodev` and `.config/acli` credentials on the host); `hull-slate` re-extracts `opencode-pty` cleanly into native guest cache while keeping `.config/opencode`, `.local/share/opencode`, and `.local/state/opencode` persistent; `hull-quartz` users enable read-only global skills with `HULL_QUARTZ_AGENTS_DIR=1` and keep repository Git identity in `.git/config`.
- **[ShellCheck container image and wrapper runtime images unavailable offline in this session]** → Run `bash -n` locally on all edited shell scripts, test `agent/launcher.sh` through `test_alignment.py` + `test_wrapper.py`, and record host ShellCheck, WSL/native Linux `adoption-run.sh`, and real-host smoke checks as explicit post-push follow-up.

## Migration Plan

1. **Pre-tag `hull-core` (branch `release-hull-ref-18`):** update `setup/family-paths.json`, `tests/test_alignment.py`, `tools/propagate.py`, `tests/test_propagate.py`, and `docs/propagation.md`; run selector checks, Python 3.9, PowerShell, and reference packaging dry-run; update `docs/validation.md` and `docs/network-contract.md`; merge `--no-ff` into `main`; verify all six propagation dry runs; create annotated tag `hull-ref-18`.
2. **Adopt `hull-ref-18` in the three storage-unchanged wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`):** dry-run + `--apply`, add empty `AGENT_CACHE_DIRS`/`AGENT_SCRATCH_DIRS`, update `docs/setup.md` (+ `docs/antigravity.md`), update runtime tests for new `tmpfs`/guest-scratch layout, sync OpenSpec `adopt-hull-ref-18`, verify checklist + `test_wrapper` + `render_docs --check` + packaging dry-run, record in `docs/validation.md`, commit, and merge into local `main`.
3. **Adopt `hull-ref-18` and migrate the three storage-migrating wrappers (`hull-opal`, `hull-quartz`, `hull-slate`):** dry-run + `--apply`, apply profile/launcher/help/docs/test migrations per D3, re-render docs/help with `--tag hull-ref-18`, confirm `migration_notes()` is empty, sync OpenSpec `adopt-hull-ref-18`, verify checklist + `test_wrapper` + `render_docs --check` + packaging dry-run, record in `docs/validation.md`, commit, and merge into local `main`.
4. **Family parity synchronization:** align identical seven-row parity tables in `docs/network-contract.md` across all seven repositories, re-run `FamilyTableAlignment` across all seven checkouts to confirm zero differences and zero active pending entries, and archive `release-hull-ref-18` in `hull-core`.
5. **Operator follow-up:** push `hull-core` `main`, tag `hull-ref-18`, and all six wrapper `main` branches; verify green GitHub CI across all seven repositories; run host follow-up (`select-tests.py --full`, `adoption-run.sh`, and real macOS/Windows smoke checks).

**Rollback before push:** delete local tag `hull-ref-18` and reset local `main` branches; discard any individual wrapper adoption with `git switch main && git branch -D adopt-hull-ref-18`.
