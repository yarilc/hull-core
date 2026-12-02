# Design

## Context

See [proposal.md](proposal.md) for motivation and scope.

Currently, `sandbox-container` bundles 7 toolchain recipes in `setup/toolchain-catalog/` and 6 mirror profiles in `setup/mirror-catalog/`, listed in `TOOLCHAIN_CATALOG` and `MIRROR_CATALOG` inside `setup/common.py`'s `MANIFEST`. All 9 standalone toolchain repositories (`go-toolchain`, `jvm-toolchain`, `python-toolchain`, `rust-toolchain`, `node-toolchain`, `rocky9-systemd-toolchain`, `al2023-systemd-toolchain`, `ubuntu-24.04-systemd-toolchain`, `docgen-toolchain`) now own those recipes and mirror profiles with dual-architecture (`x86_64` and `aarch64`) support and file-based installation workflows (`--container-toolchain add <recipe.json>`, `--container-mirror add <profile.json>`). None of the 9 repositories call `toolchains.catalog()`, `mirrors.CATALOG`, or `mirror_policy.profile(..., catalog=...)`.

The five sibling agent wrappers (`claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`) are currently on `sandbox-ref-38` and copy `setup/toolchain-catalog/*` and `setup/mirror-catalog/*` in their `tests/test_reference_copy.py` manifests. Per `docs/propagation.md`, shared-component changes land and are tagged in `sandbox-container` first, then adopted into sibling wrappers via `tools/propagate.py`.

## Goals / Non-Goals

**Goals:**
- Remove `setup/toolchain-catalog/` and `setup/mirror-catalog/` and all bundled-catalog lookup, validation, and listing code cleanly from `setup/common.py`, `setup/toolchains.py`, `setup/mirrors.py`, `network/mirror_policy.py`, and `launcher/core.sh`.
- Simplify `--container-toolchain add <recipe.json>` and `--container-mirror add <profile.json>` to treat every argument strictly as a file path, without backward-compatibility shims or migration messages for removed bare catalog names.
- Keep `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, and `tools/windows-validate.ps1` self-contained without depending on bundled catalog files or clobbering operator-installed mirror profiles.
- Ensure `tools/propagate.py --apply` leaves no empty catalog directories behind when sibling wrappers adopt the resulting `sandbox-ref-N` tag.
- Replace bundled catalog docs in `README.md` and `docs/setup.md` with file-based operator workflows and a concise index of the 9 standalone toolchain repositories, leaving historical logs untouched.

**Non-Goals:**
- Preserving CLI backward compatibility for removed bare catalog names (the project is still in pre-release development with no external users).
- Modifying the 5 sibling wrapper repositories or the 9 standalone toolchain repositories in this change (sibling adoption happens as a separate follow-up propagation pass after tagging `sandbox-ref-49`).
- Changing the toolchain library on-disk format (`toolchain.json`, `index.json`, `toolchains.md`, `.images`), recipe schemas (schema 1 / schema 2, `registries`, `notes`, `images`), or mirror library on-disk format (`~/.local/share/sandbox-mirrors/<name>.json`, `.sandbox-mirrors.json`).
- Rewriting historical entries in `docs/validation.md` or historical cells in `docs/network-contract.md`.

## Decisions

### D1. File-only `add` with no catalog compatibility shim
In `setup/toolchains.py` (`resolve_recipe`) and `setup/mirrors.py` (`resolve_profile`):
1. If `WINDOWS_ENTRY` is set and the argument matches a Windows drive or UNC prefix, translate it with `windows_path()` first (unchanged).
2. Unconditionally treat `argument` as a file path, enforcing `check_recipe_location()` / `check_outside_mounts()` before opening or reading it via `load_recipe()` / `load_profile()`.

**Rationale:** Because no external operators rely on the pre-release bundled catalog names, adding a special-case `bare_catalog_name()` branch and deprecation message would be dead transition code. Treating every argument uniformly as a file path keeps both `resolve_recipe()` and `resolve_profile()` minimal and guarantees writable-mount / symlink checks apply to every input without exception.

**Alternatives considered:**
- Detecting bare non-existent names (`not os.path.lexists(argument)`) to print a custom "bundled catalogs were removed" migration hint: rejected as unnecessary backward-compatibility complexity during pre-release development.

### D2. Remove dead catalog code across `setup/` and `network/mirror_policy.py`
- `setup/common.py`: Delete `TOOLCHAIN_CATALOG` and `MIRROR_CATALOG` and remove `*TOOLCHAIN_CATALOG, *MIRROR_CATALOG` from `MANIFEST`. Linux setup (`setup/setup.py`), Windows installer (`setup/common.py --manifest` -> `launcher/windows/install.ps1`), and macOS staging (`launcher/macos/entry.py`, `launcher/macos/guest.py`) all read `MANIFEST` dynamically, so they shrink automatically with no extra wiring.
- `setup/toolchains.py`: Remove `CATALOG`, `catalog()`, `verify_catalog_engine()`, `catalog_name()`, and the now-unused `from revisions import linux_architecture` import. Simplify `listing()` to emit `Toolchain library: <path>`, `'No toolchains are installed.'` when empty, and one row per installed toolchain. Update CLI usage strings (`add <recipe.json>`).
- `setup/mirrors.py`: Remove `CATALOG`, `catalog_name` import, `catalog=False` parameters on `load_profile()` and `profiles()`, and the catalog-listing loop in `main()`. Emit `'No mirror profiles are installed.'` in `list` when no profiles are installed (symmetric with `toolchains.py`; uppercase `No` does not match profile-name regexes `^[a-z0-9]...`). Update `USAGE` (`add <profile.json>`).
- `network/mirror_policy.py`: Remove the unused `catalog` keyword argument from `prefix_config()`, `upstream()`, and `profile()`. All LAN address validation (`lan_addresses()`) and HTTPS/path rules remain unchanged.
- `launcher/core.sh`: Update `--container-help` and `launch-env` refusal usage strings from `<recipe.json|name>` / `<profile.json|name>` to `<recipe.json>` / `<profile.json>`.

**Rationale:** `setup/toolchains.py`, `setup/mirrors.py`, `network/mirror_policy.py`, and `launcher/core.sh` are part of `SHARED_CODE` digested by qualification and run inside the trusted egress proxy. Keeping dead `catalog=True` branches or unused `CATALOG` helpers adds unnecessary attack surface and maintenance overhead.

**Alternatives considered:**
- Keeping `catalog=False` as a deprecated no-op keyword in `mirror_policy.profile()` for external compatibility: verified via `git grep` across all 9 standalone toolchain repositories and all 5 sibling wrappers that zero external callers pass `catalog=`.

### D3. Self-contained temporary fixtures in `tools/mirror-validate.{sh,ps1}` and `tools/windows-validate.ps1`
- `tools/mirror-validate.sh` and `tools/mirror-validate.ps1`:
  - Remove the `setup/mirror-catalog/{rocky9,al2023}.json` file checks from build-context preflight; preflight validates `Containerfile`, `.containerignore`, and `network/.containerignore` alignment.
  - Generate temporary self-contained RPM profile files (`validate-mirror-rocky9.json` and `validate-mirror-al2023.json`) inside the validator's existing protected temporary profiles folder alongside `validate-mirror-langs.json`, using architecture-appropriate public Rocky Linux 9 and pinned AL2023 `2023.12.20261120` split-CDN URLs (`x86_64` by default on Windows/x86_64; `uname -m` `aarch64` selection in `mirror-validate.sh` when run on ARM64 Linux).
  - Run file-based `add`, `list`, `verify`, overlap/`/tmp` refusals, and live/nested sessions against `validate-mirror-rocky9`, `validate-mirror-al2023`, and `validate-mirror-langs`.
  - Using dedicated `validate-mirror-rocky9` and `validate-mirror-al2023` profile names also fixes a latent hazard in `mirror-validate.ps1` (which shares the Podman Machine user's mirror library): validation runs can no longer overwrite an operator's existing `rocky9` or `al2023` profile (for instance a corporate LAN mirror).
- `tools/windows-validate.ps1`:
  - Remove `Copy-Item ... setup\toolchain-catalog\node24.json` and the `Toolchain by name` (`add node24`) case.
  - Write a self-contained inline pinned `validate-node24.json` recipe file (pinned Node.js 24.22.3 `linux-x64` HTTPS tarball + SHA-256) into `$recipeFolder`, exercising Windows-drive recipe path translation, HTTPS archive download + SHA-256 verification, runtime image check, `list`, and saved worktree scope without needing bundled catalogs.

**Alternatives considered:**
- Reading profiles/recipes from sibling standalone repositories (`../rocky9-systemd-toolchain`, `../node-toolchain`): rejected because `tools/mirror-validate.{sh,ps1}` and `tools/windows-validate.ps1` are run on standalone checkouts and operator machines that may not clone all 9 toolchain repos beside `sandbox-container`.

### D4. Empty-directory pruning in `tools/propagate.py`
When `tools/propagate.py --apply` deletes each file in `result['removed']`, walk upward from `file_path.parent` while `parent != target`, calling `parent.rmdir()` and stopping on the first `OSError` (directory non-empty).

**Rationale:** Deleting all 12 catalog files from a sibling wrapper on `sandbox-ref-38` otherwise leaves empty `setup/toolchain-catalog/` and `setup/mirror-catalog/` directories in the wrapper's working tree. `rmdir()` never deletes non-empty directories, so any unrelated/untracked files are safe and `target` itself is never touched.

### D5. Test suite and documentation updates
- `tests/test_toolchains.py`: Remove bundled-catalog tests (`test_catalog_refuses_local_images`, `test_add_by_catalog_name`, `test_unknown_catalog_name_fetches_nothing`, `test_list_shows_available_catalog_recipes`, `test_catalog_accepts_only_pinned_remote_sources`, `test_catalog_recipes_are_not_location_checked`, `test_release_catalog_is_pinned_and_installed`, `test_release_catalog_selects_native_archive_and_refuses_unreviewed_recipes`, plus `catalog_recipe`/`use_catalog` helpers). Add tests verifying:
  - a non-existent path/name passed to `add` fails without fetching or creating the library, and any argument resolving inside a writable mount is refused before reading;
  - `list` reports only installed toolchains (or empty message) without querying the engine;
  - `common.MANIFEST` contains no `setup/toolchain-catalog/` paths and `setup/toolchain-catalog` does not exist in `ROOT`.
- `tests/test_mirror_profiles.py`: Remove `MIRROR_CATALOG` import, `self.catalog` / `patch.object(mirrors, 'CATALOG', ...)` setup, `catalog=True` assertions, and `test_release_catalog_uses_reviewed_public_rpm_prefixes`. Add tests verifying file-only `add` refusal for non-existent/in-workspace paths, empty `list` output (`No mirror profiles are installed.`), and absence of `setup/mirror-catalog/` in `MANIFEST` and `ROOT`.
- `tests/test_launcher.py`: Update `test_toolchain_command_dispatch` usage/help assertions (`<recipe.json>`) and `test_mirror_command_dispatch` (remove `setup/mirror-catalog` fixture copy; verify `list` prints `Mirror library:` and `No mirror profiles are installed.`).
- `tests/test_mirror_validate.py`: Update synthetic checkout builder (drop `setup/mirror-catalog/` creation), stub assertions, and `RESULT` string assertions to match generated temporary validation profiles (`validate-mirror-rocky9`, `validate-mirror-al2023`, `validate-mirror-langs`).
- `tests/test_network_runtime.py` & `tests/run-runtime.sh`: Remove `setup/toolchain-catalog` copytree in `setUp()`, remove `test_documented_toolchain_examples_in_an_offline_session` (which existed solely to exercise the 6 bundled catalog names; each standalone kit now owns its own smoke suite), and remove the unused `SANDBOX_TOOLCHAIN_EXAMPLES` env passthrough in `tests/run-runtime.sh`.
- `tests/test_propagate.py`: Add a test confirming that removing every shared file in a subdirectory prunes the empty subdirectory while leaving non-empty directories intact.
- `README.md` & `docs/setup.md`: Update toolchain and mirror sections to show file-path usage (`--container-toolchain add <recipe.json>`, `--container-mirror add <profile.json>`), add a concise reference table linking the 9 standalone toolchain kit repositories (`go-toolchain`, `jvm-toolchain`, `python-toolchain`, `rust-toolchain`, `node-toolchain`, `rocky9-systemd-toolchain`, `al2023-systemd-toolchain`, `ubuntu-24.04-systemd-toolchain`, `docgen-toolchain`), remove the old bundled catalog pin table and `SANDBOX_TOOLCHAIN_EXAMPLES` line, and update macOS/Windows toolchain notes accordingly.

## Risks / Trade-offs

- **[Qualification hash & proxy image refresh on upgrade]** → Modifying `SHARED_CODE` modules (`setup/toolchains.py`, `setup/mirrors.py`, `network/mirror_policy.py`, `launcher/core.sh`) invalidates prior qualification receipts and updates `network/mirror_policy.py` inside the proxy image. Running `--container-setup` (or `--container-install` on Windows) refreshes the release, rebuilds the proxy image when needed, and re-qualifies cleanly; no manual migration is required.
- **[Sibling wrappers still carry bundled catalogs until propagation]** → All 5 sibling wrappers are on `sandbox-ref-38` and will adopt `sandbox-ref-49` (combining `sandbox-ref-39`..`48` plus catalog removal) in one follow-up propagation pass after this change is tagged. `tools/propagate.py`'s review warnings will also flag any wrapper-owned files referencing `setup/toolchain-catalog/` or `setup/mirror-catalog/` (such as each wrapper's `tests/test_network_runtime.py`).
- **[Validator RPM URLs can age if AL2023 pins rotate]** → `tools/mirror-validate.{sh,ps1}` already embed `validate-mirror-langs` inline; embedding the pinned Rocky 9 and AL2023 `2023.12.20261120` validation fixture URLs follows the exact same pattern and keeps validators decoupled from sibling repositories.

## Migration Plan

1. Implement and validate all changes in `sandbox-container` on a feature branch (unit tests on host Python, containerized `localhost/docgen:1.0.0` Python 3.12, Rocky 9 Python 3.9, ShellCheck 0.11.0, plus container runtime modes `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default runtime, and `--network` per `docs/propagation.md`).
2. Record validation results in `docs/validation.md`, update the `sandbox-container` reference row in `docs/network-contract.md`, archive the OpenSpec change, merge to `main`, and create annotated tag `sandbox-ref-49`.
3. Follow-up (outside this change): propagate `sandbox-ref-38 -> sandbox-ref-49` to `claude-container`, `codex-container`, `opencode-container`, `pi-container`, and `antigravity-container` using `tools/propagate.py` (which deletes their 12 bundled catalog files and prunes `setup/toolchain-catalog/` and `setup/mirror-catalog/`).
4. Rollback: if an unforeseen defect surfaces before propagation, revert the merge commit on `main` (existing installed user libraries are untouched).
