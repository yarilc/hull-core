# Design

## Context

- **Heads measured during planning (2026-12-24).** Each repository is clean
  on `main`:
  - `hull-core` `4951b49`;
  - `hull-amber` `a10c33b`, `hull-cobalt` `ae3ae82`, `hull-jade` `857e4a2`,
    `hull-opal` `d11c68e`, `hull-quartz` `29ef2c3`, `hull-slate` `d52a0f6`.

  The six wrappers pin `hull-ref-22`. `launcher/core.sh` is unchanged since
  `hull-ref-22`, so every wrapper already runs the reference's launcher.
- **Inventory.** During planning, a session script parsed each
  `tests/test_runtime.py` at these heads with `ast` and listed the cases of
  its `RuntimeTests` class. It found the same 74 names that the map lists at
  the commits of `share-runtime-cases`, including `hull-jade` after
  `add-jade-nano-editor`. Cases per repository: S 22, C 19, X 17, A 21,
  O 23, P 19, R 8. The map's letters are S `hull-core`, C `hull-amber`,
  X `hull-jade`, A `hull-cobalt`, O `hull-slate`, P `hull-quartz` and
  R `hull-opal`. The script is not kept.
- **How the cases run.** The default mode of `tests/run-runtime.sh` discovers
  only `tests/test_runtime.py`. `hull-core`'s module already imports
  `SessionEngineTests` from `tests/engine_runtime_cases.py`, the precedent
  that this change follows:
  - the shared module reads `REAL_ROOT`, `REAL_PROFILE`, `REAL_WRAPPER` and
    `real_env()` from `tests/sandbox_profile.py`;
  - it is listed in `SHARED_TESTS` and `REAL_READERS` of
    `tests/test_alignment.py`, whose `engine_runtime_case_problems()` checks
    the import;
  - `migration_notes()` in `tools/propagate.py` repeats that rule, and
    `test_engine_case_migration_agrees_with_the_alignment_check` keeps the
    two in agreement;
  - the `engine-runtime-cases` area of `tools/test-areas.json` selects the
    full default mode;
  - `docs/propagation.md` has "First adoption with the shared engine cases".
- **The reference's cases.** `hull-core`'s 22 `RuntimeTests` cases run
  `hull-core.sh --hull-shell` with `HULL_CORE_` literals. Of these:
  - `test_build_context_excludes_sensitive_and_unrelated_files` and
    `test_image_smoke_both_state_modes` check the image. `tests/image-smoke.sh`
    also checks that neither `claude` nor `openspec` is installed;
  - `test_bash_arguments_and_status_without_tty` runs the entry with `-c`.
    Only the reference's entrypoint is Bash, so a wrapper's entry would pass
    those arguments to its agent;
  - `test_effective_hardening_and_budgets_in_every_unrestricted_variant`
    asserts `! command -v claude` and `! command -v openspec`;
  - the other cases test shared behavior. Their expected paths come from
    profile values: the home, the configuration directory and its variable,
    and the `HULL_CORE_` variables.
- **Profile values that change the expectations** (`agent/profile.json`,
  `native`):

  | Product | `config_home` | `config_dir_env` | `shared_dirs` | `cache_dirs` | `scratch_dirs` | `exec_tmp` |
  | --- | --- | --- | --- | --- | --- | --- |
  | `hull-core` | `.config/hull-core` | `HULL_CORE_CONFIG_DIR` | none | none | none | no |
  | `hull-amber` | `.claude` | `CLAUDE_CONFIG_DIR` | none | none | none | no |
  | `hull-cobalt` | `.gemini` | `HULL_COBALT_CONFIG_DIR` | none | none | none | yes |
  | `hull-jade` | `.codex` | `CODEX_HOME` | none | none | none | no |
  | `hull-opal` | `.rovodev` | `HULL_OPAL_CONFIG_DIR` | `.config/acli` | `.local/share/acli` (exec) | none | no |
  | `hull-quartz` | `.pi` | `HULL_QUARTZ_CONFIG_DIR` | none | none | none | no |
  | `hull-slate` | `.config/opencode` | `HULL_SLATE_CONFIG_DIR` | `.local/share/opencode`, `.local/state/opencode` | `.cache/opencode` (exec) | `.local/share/opencode/log` | yes |

  Every home is `/hull-home`. `exec_tmp` makes `/tmp` and the shared-state
  home executable (`launcher/core.sh`, `core_mounts_image` and the home
  mount). The budget defaults (6 GiB, 4 CPUs, 1024 tasks), the tmpfs sizes,
  the toolchain library, the toolchain state area
  `.config/hull-toolchain-state`, and the isolated `.cache` and `.npm`
  overlays all belong to the shared core, not to the profile.
- **What the session can run.** The session engine holds no
  `localhost/hull-core:latest`. With a runtime image, a session runs the
  cases that need at most two running containers. `SessionEngineTests`
  stop at `newuidmap` (shared memory, `session-environment.md`, "Runner
  modes").
- **Selector.** For the planned files, `tools/areas.py` `select()` with the
  new area of D9 selects:
  - the unit modules `test_adoption_run`, `test_alignment`, `test_areas`,
    `test_parity`, `test_propagate`, `test_release_run`, `test_runtime` and
    `test_update_check`;
  - the default runtime mode `""`;
  - the checks diff, guidelines, render and legacy;
  - Python 3.9 compilation of the changed Python files;
  - the change's `openspec validate`.

## Goals / Non-Goals

**Goals:**

- One text for the runtime cases of shared behavior, run by every product
  against its own image and profile.
- Every wrapper case judged once, with an outcome that the map records, so
  that no adoption loses coverage.
- A checkout check in every product's CI and a plan line for each adoption.

**Non-Goals:**

- Editing a wrapper repository. The adoptions of `hull-ref-23` do that.
- Sharing `tests/run-runtime.sh`, adding a runner mode, or changing the
  profile schema, a `Containerfile` or `tools/update-inputs.json`.
- The network and setup runtime cases, and `SessionEngineTests`.
- A tag.

## Decisions

### D1. One imported module: `tests/common_runtime_cases.py`

The module defines `CommonRuntimeTests`, its helpers and its base class
setup. Each product's `tests/test_runtime.py` imports it on a line of its
own:

```python
from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)
```

- **No `test_` prefix.** Unit discovery (`tools/parallel_tests.py`) does not
  load the module twice, and the modes map needs no new key.
- **No runner change.** The default mode runs `CommonRuntimeTests`,
  `SessionEngineTests` and the product's own `RuntimeTests`. `-k
  CommonRuntimeTests` selects the shared class alone.
- **Helpers.** The module imports `engine_budgets` and `start_crowd` from
  `engine_runtime_cases`, and does not define them again.

Alternatives considered:

- **Add the cases to `tests/engine_runtime_cases.py`.** It would mix two
  perimeters under a name that says "engine". `share-runtime-cases` design
  D2 planned a module of its own for this.
- **Per-product copies with a name check.** A name check finds a missing
  case, not a copy whose text drifted.

### D2. What the module reads

- From `tests/sandbox_profile.py`:
  - `REAL_ROOT`;
  - `REAL_PROFILE`: the image, `home`, `config_home`, `config_dir_env`,
    `shared_dirs`, `cache_dirs`, `scratch_dirs`, `exec_tmp`,
    `protected_env`, `label_namespace` and `label('session')`;
  - `REAL_WRAPPER`;
  - `real_env()`: `NETWORK`, `MAINTENANCE`, `IMAGE`, `ENGINE`, `STATE_DIR`,
    `PODMAN`, `MEMORY_LIMIT`, `CPU_LIMIT`, `PIDS_LIMIT`, `RUN_TIMEOUT`,
    `TOOLCHAINS`, `READONLY_STATE`, `AGENTS_DIR`, `TRUST_HOST_CA` and
    `CA_BUNDLE`, all in `SUFFIXES` today.
- **The image** is the profile's variable if set, else
  `REAL_PROFILE.image('agent', 'latest')`, as in the engine module.
- **Harness settings** stay neutral:
  - `HULL_RUNTIME_TESTS=1` enables the class;
  - `HULL_TEST_STATE_ROOT` holds the native directories and the workspace
    root, with `REAL_ROOT / '.test-state'` as fallback
    (`parents=True, exist_ok=True`);
  - `CONTAINER_HOST` and `XDG_RUNTIME_DIR` are forwarded when set;
  - temporary paths are resolved with `.resolve()`.
- **The entry** runs as `bash <entry>`, so it does not depend on the file's
  mode bit.
- **The session environment** is the reference's base:
  - `PATH`, `HOME` (a synthetic host home), `TMPDIR` (the native directory);
  - the network variable set to `unrestricted`, the maintenance variable set
    to `1`, the image, the engine variable set to `0` and the state
    variable.

The module joins `SHARED_TESTS` as a literal entry, so the identifier scan
covers it, and it joins `REAL_READERS`. It names no agent identifier.

### D3. Expectations from the profile

Each `HULL_CORE_` literal becomes `real_env(<suffix>)`. Each reference path
becomes its profile value, by these rules:

- **Configuration.** `$HULL_CORE_CONFIG_DIR` becomes
  `$<config_dir_env>`. The shared host source `~/.config/hull-core` becomes
  `<host home>/<config_home>`, and in isolated mode
  `<state>/<config_home>`.
- **Shared directories.** Each `shared_dirs` entry is checked like the
  configuration directory: written in the session, then found in the host
  source.
- **Temporary storage.** Without `exec_tmp`, `/tmp` is `noexec` and refuses
  execution, as in the reference. With it, `/tmp` allows execution. `/var/tmp`
  and `/run` stay `noexec` in every product.
- **Ephemeral home.** The image leftover goes into
  `<home>/<first component of config_home>`. The traversal check
  `test -x` applies to the parent of the configuration directory only when
  `config_home` has more than one component.
- **CA bundle.** `<home>/ca/bundle.pem`.
- **Labels.** `REAL_PROFILE.label('session')` and `label_namespace`.
- **No agent command.** The shared cases assert no command name except
  `openspec`, which no image bundles. `hull-core`'s image smoke script keeps
  `! command -v claude`.

A case that needs a profile value the product does not declare is skipped,
and the reason names the value, for example `the profile declares no
cache_dirs or scratch_dirs`.

### D4. The shared cases

**Moved from `hull-core`** (19, the same names):

| Case | Profile values | Folded in |
| --- | --- | --- |
| `test_image_environment_defaults_are_cleared_and_delegation_is_refused` | `IMAGE`, `STATE_DIR`, `PODMAN` | an image `DOCKER_HOST` default is cleared too (A) |
| `test_effective_hardening_and_budgets_in_every_unrestricted_variant` | budget variables | `! command -v claude` removed |
| `test_process_rlimit_counts_per_container` | `PIDS_LIMIT` | none |
| `test_session_lifetime_limit_and_early_exit` | `RUN_TIMEOUT` | none |
| `test_sensitive_workspace_refused_before_engine` | `STATE_DIR` | none |
| `test_explicit_temporary_mounts_and_lifecycle` | `exec_tmp` | a full `/tmp` fails with `ENOSPC` (X) |
| `test_pseudo_terminals_and_device_masks` | none | none |
| `test_toolchain_library_sources_environment_and_read_only_mount` | none | none |
| `test_toolchain_library_can_be_omitted` | `TOOLCHAINS` | none |
| `test_runtime_permissions_are_measured_separately` | configuration | none |
| `test_mount_boundary_identity_and_persistence` | configuration, `shared_dirs` | `shared_dirs` persistence (R, O); a host `~/.gitconfig` is never mounted (P) |
| `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` | `home`, `config_home` | the image home stays clean around the shared directories (R) |
| `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` | `READONLY_STATE`, `AGENTS_DIR` | none |
| `test_isolated_profiles_do_not_import_or_merge` | configuration | none |
| `test_toolchain_state_persists_between_shared_sessions` | none | none |
| `test_real_worktree_and_outside_metadata` | none | none |
| `test_ca_mount_and_environment` | `home`, `TRUST_HOST_CA`, `CA_BUNDLE` | none |
| `test_exit_code_and_concurrent_sessions` | none | none |
| `test_bounded_signal_shutdown_preserves_other_session` | `STATE_DIR` | the application receives the forwarded signal (XOP) |

**New, folded from wrapper cases** (6):

| Case | From | Behavior |
| --- | --- | --- |
| `test_session_carries_only_the_ownership_label` | O | the running session carries `<namespace>.session` and no other `<namespace>.*` label, and no owned container remains after it exits |
| `test_concurrent_reservation_with_stopped_container` | XOP | with a stopped `<prefix>-08`, two concurrent sessions take `-9` and `-10`, and only `-08` remains after them |
| `test_nonterminal_input_exit_status_and_pty` | XOP, R, S | pipe and file input without a terminal, status 125 kept, a terminal only with terminal stdin and stdout, and `--hull-shell -c` argument boundaries |
| `test_containerized_caller_with_remapped_socket` | XO, P | a wrapper run inside a container through a remapped launch socket gives its session no socket, no `CONTAINER_HOST` and no `DOCKER_HOST`, and keeps file ownership |
| `test_profile_cache_and_scratch_directories` | O, R | each `cache_dirs` entry is guest cache: warm across sessions, absent from the host, executable only with `exec`; each `scratch_dirs` entry is per-session and absent from the host |
| `test_toolchain_cannot_set_agent_variables` | A | `--hull-toolchain add` rejects a recipe that sets `config_dir_env`, or the first full name of `protected_env` when the profile has one, and the session keeps the launcher's value |

The containerized caller case needs a Unix launch service and skips without
one, with the reason. It runs the product image as the caller, because every
image holds Bash, Python 3 and the Podman client.

**Kept in `hull-core`'s `RuntimeTests`** (3, `image`):
`test_build_context_excludes_sensitive_and_unrelated_files`,
`test_image_smoke_both_state_modes` and
`test_bash_arguments_and_status_without_tty`. They keep the helpers they
use, and the module no longer imports `engine_budgets` or `start_crowd`.

### D5. The outcome of every wrapper case

`dropped` means that the adoption removes the case, because the named
shared case covers it. `kept` means that the case stays in the wrapper's
`RuntimeTests`. `split` names the part that stays.

| Case | Repositories | Class | Outcome | Shared case |
| --- | --- | --- | --- | --- |
| `test_account_session_has_no_bus_and_uses_file_tokens` | A | agent | kept | none |
| `test_acli_plugin_guest_cache_is_writable_executable_and_warm` | R | shared (profile) | dropped | `test_profile_cache_and_scratch_directories` |
| `test_antigravity_settings_win_over_toolchain_variables` | A | shared (profile) | split: the `AGY_CLI_DISABLE_AUTO_UPDATE=true` session value stays (agent) | `test_toolchain_cannot_set_agent_variables` |
| `test_bash_arguments_and_status_without_tty` | S | image | kept in `hull-core` | none |
| `test_both_state_modes` | R | agent | kept: it runs the ACLI login gate in both state modes | none |
| `test_bounded_signal_shutdown_preserves_other_session` | SC | shared | moved (S), dropped (C) | same name |
| `test_build_context` | O | image | kept | none |
| `test_build_context_allows_only_required_inputs` | A | image | kept | none |
| `test_build_context_excludes_sensitive_and_unknown_inputs` | XP | image | kept | none |
| `test_build_context_excludes_sensitive_and_unrelated_files` | SC | image | kept | none |
| `test_ca_mount_and_environment` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_concurrent_reservation_with_stopped_container` | XOP | shared | folded in as a new case, dropped | same name |
| `test_connection_defaults_are_cleared_without_an_engine` | A | shared | dropped, `DOCKER_HOST` folded in | `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_containerized_caller_and_leftover_delegation_refusal` | P | shared | dropped; the refusal is covered | `test_containerized_caller_with_remapped_socket`, `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_containerized_caller_with_remapped_socket` | XO | shared | folded in as a new case, dropped | same name |
| `test_declared_runtime_limits_and_owned_id` | P | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_effective_hardening_and_budgets` | XAOP | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_effective_hardening_and_budgets_in_every_unrestricted_variant` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_exit_code_and_concurrent_sessions` | SCA | shared | moved (S), dropped (CA) | same name |
| `test_explicit_temporary_mounts` | A | shared (profile) | dropped | `test_explicit_temporary_mounts_and_lifecycle` |
| `test_explicit_temporary_mounts_and_lifecycle` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_gitconfig_is_never_mounted_and_skills_are_an_opt_in` | P | shared (profile) | dropped, `.gitconfig` folded in | `test_mount_boundary_identity_and_persistence`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_global_skills_are_read_only_only_on_exact_opt_in` | R | shared (profile) | dropped | `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_home_layout_tools_and_isolated_state` | P | shared (profile) | split: the tool list and the `fd` search stay (image) | `test_shared_state_ephemeral_home_ignores_image_layer_leftovers`, `test_isolated_profiles_do_not_import_or_merge`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_identity_storage_hardening_and_ephemeral_lifetime` | P | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_image_and_mount_boundaries` | X | shared | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_image_default_host_is_removed` | O | shared | dropped | `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_image_environment_defaults_are_cleared_and_delegation_is_refused` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_image_smoke` | A | image | kept | none |
| `test_image_smoke_both_state_modes` | SC | image | kept | none |
| `test_isolated_profiles_do_not_import_or_merge` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_isolated_state_persists` | O | shared (profile) | dropped | `test_isolated_profiles_do_not_import_or_merge` |
| `test_lifetime_limit` | O | shared | dropped | `test_session_lifetime_limit_and_early_exit` |
| `test_mount_boundary_identity_and_persistence` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_mount_boundary_identity_and_state` | A | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_mounts_state_identity_and_entrypoint` | O | shared (profile) | split: the `.claude` refusal, provider forwarding, XDG bases and the versioned image smoke stay (agent, image) | `test_mount_boundary_identity_and_persistence`, `test_profile_cache_and_scratch_directories` |
| `test_native_help_and_api_missing_key_without_tty` | A | agent | kept | none |
| `test_native_help_and_version_without_tty` | C | agent | kept | none |
| `test_native_lifetime_timeout` | P | shared | dropped | `test_session_lifetime_limit_and_early_exit` |
| `test_native_pi_help_version_npm_git_and_no_bun` | P | agent | kept | none |
| `test_nonterminal_input_exit_status_and_pty` | XOP | shared | folded in as a new case, dropped | same name |
| `test_openspec_is_not_bundled_in_the_image` | R | image | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_opentui_renderer` | O | agent | kept | none |
| `test_owned_cleanup_leaves_no_session` | R | shared (profile) | dropped | `test_exit_code_and_concurrent_sessions` |
| `test_private_state_and_readonly_mode` | P | shared (profile) | dropped | `test_runtime_permissions_are_measured_separately`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_process_limit_enforced` | OP | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_process_rlimit_counts_per_container` | SCXAOP | shared | moved (S), dropped (CXAOP) | same name |
| `test_pseudo_terminals_and_device_masks` | SCXAOP | shared | moved (S), dropped (CXAOP) | same name |
| `test_read_only_state` | O | shared (profile) | dropped | `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_real_worktree_and_outside_metadata` | SCA | shared | moved (S), dropped (CA) | same name |
| `test_real_worktrees` | XO | shared | dropped | `test_real_worktree_and_outside_metadata` |
| `test_runtime_file_modes_by_execution_path` | A | shared (profile) | dropped | `test_runtime_permissions_are_measured_separately` |
| `test_runtime_permissions_are_measured_separately` | SC | shared (profile) | moved (S), dropped (C) | same name |
| `test_sensitive_home_refused` | OP | shared | dropped | `test_sensitive_workspace_refused_before_engine` |
| `test_sensitive_workspace_refused_before_engine` | SCXA | shared | moved (S), dropped (CXA) | same name |
| `test_session_carries_only_the_ownership_label` | O | shared (profile) | folded in as a new case, dropped | same name |
| `test_session_lifetime_limit_and_early_exit` | SCXA | shared | moved (S), dropped (CXA) | same name |
| `test_shared_acli_config_is_writable_and_image_home_is_clean` | R | shared (profile) | dropped, folded in | `test_mount_boundary_identity_and_persistence`, `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` |
| `test_shared_gemini_state_is_the_default` | A | shared (profile) | dropped | `test_isolated_profiles_do_not_import_or_merge` |
| `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` | S | shared (profile) | moved | same name |
| `test_shell_mode_is_independent_of_the_application` | R | shared | dropped | `test_nonterminal_input_exit_status_and_pty` |
| `test_signal_delivery_owned_cleanup_and_stubborn_process` | XOP | shared | dropped, signal receipt folded in | `test_bounded_signal_shutdown_preserves_other_session`, `test_concurrent_reservation_with_stopped_container` |
| `test_state_and_all_ephemeral_locations` | X | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence`, `test_explicit_temporary_mounts_and_lifecycle` |
| `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` | S | shared (profile) | moved | same name |
| `test_stubborn_shutdown_preserves_unrelated_container` | A | shared | dropped | `test_bounded_signal_shutdown_preserves_other_session` |
| `test_tmpfs_capacities_noexec_and_exhaustion` | X | shared (profile) | dropped, `ENOSPC` folded in | `test_explicit_temporary_mounts_and_lifecycle` |
| `test_toolchain_library_can_be_omitted` | SCXAOP | shared | moved (S), dropped (CXAOP) | same name |
| `test_toolchain_library_sources_environment_and_read_only_mount` | SCXAOP | shared | moved (S), dropped (CXAOP) | same name |
| `test_toolchain_state_persists_between_shared_sessions` | S | shared | moved | same name |
| `test_tools_and_codex_sandbox_without_capabilities` | X | agent | kept | none |
| `test_tools_without_capabilities` | AO | image | kept | none |
| `test_unauthenticated_version_and_argument_boundaries` | R | agent | kept | none |
| `test_version` | O | agent | kept | none |
| `test_yolo_resolved_permission` | O | agent | kept | none |

Two rows change class:

- `test_both_state_modes` becomes `agent`, because every launch runs the
  ACLI login gate;
- `test_openspec_is_not_bundled_in_the_image` is dropped, because the moved
  hardening case asserts `! command -v openspec` in every product.

### D6. Comparison before the move

A row of D5 decides each case as a whole. The parts below it are settled by
comparison, as `share-runtime-cases` design D4 did for the engine cases.
Before the module is written, the Runner compares each `dropped` or `split`
wrapper case with its shared case, after replacing the product names. A
session script under the scratch directory prints the comparison. Each
difference gets one of three outcomes:

- **Folded in.** An assertion on shared behavior that the shared case lacks.
  It joins the shared case, with its expectation from the profile (D3).
- **Kept.** An assertion on the wrapper's own image or agent. The map lists
  it, and the adoption keeps it in the wrapper's `RuntimeTests`.
- **Dropped.** A difference of the wrapper's harness, such as an
  agent-named root variable, a project name, a helper name or wording.

The folds in D4 are the ones found during planning. The comparison can find
more, and it cannot remove a D4 fold without a reason in the record. The
map lists every difference with its outcome. If a difference needs a
profile value that `Profile` does not expose, it is kept in the wrapper,
because the profile schema does not change.

### D7. The checkout check

`tests/test_alignment.py` generalizes `engine_runtime_case_problems()` into
one helper for a module and a class name. It applies the helper twice:

- `engine_runtime_cases` and `SessionEngineTests`, with today's messages;
- `common_runtime_cases` and `CommonRuntimeTests`.

The rule is the same for both: the module imports the class from the module
at module level, without an alias or a relative import, and defines no class
of that name. A failure names `tests/test_runtime.py`. The checkout test
that runs it gets two mutation cases on a temporary copy, as for the engine
cases: the import removed, and a class of that name added.

The check reaches a wrapper with `hull-ref-23`. The same adoption adds the
import, so wrapper CI passes as soon as it adopts.

### D8. Adoption

- **Migration line.** `migration_notes()` prints:

  > `tests/test_runtime.py: import CommonRuntimeTests with from
  > common_runtime_cases import CommonRuntimeTests, remove the cases that the
  > runtime case map marks as dropped, and keep the image and agent cases
  > (docs/propagation.md, "First adoption with the shared runtime cases")`

  It prints the line while the import is missing or the class is defined.
  The tool copies the rule of D7, with the comment that names it.
- **Agreement test.** `tests/test_propagate.py` gets
  `test_common_case_migration_agrees_with_the_alignment_check`, with the
  forms of the engine test: import, import among names, aliased import,
  relative import, import inside a function, import with its own class, and
  a nested own class.
- **Plan tests.** A target without the import (the form of `hull-jade`), a
  target with an own class, and a migrated target.
- **Procedure.** `docs/propagation.md` gets "First adoption with the shared
  runtime cases" after "First adoption with the shared engine cases". It
  covers:
  - the import line;
  - removing the `dropped` cases and the helpers that only they used;
  - keeping the `kept` cases and the kept parts of `split` cases, as the
    map lists them;
  - that the checklist runs the full default mode, so the shared cases run
    against the wrapper's own image.

  Each step names the map's section.

Alternative considered: a plan line for each wrapper case that the map
drops. It would need the map in a form the tool reads, for one adoption
cycle. The adoption section and the map are enough.

### D9. Test selection

`tools/test-areas.json` gets the area `common-runtime-cases`:

```json
{"name": "common-runtime-cases",
 "paths": ["tests/common_runtime_cases.py"],
 "unit": ["test_runtime"], "modes": [""]}
```

The agent image is prepared for every mode (`images.always`), so the area
needs no `prepare`. A changed module selects the full default mode in
`hull-core` through the area, and in an adoption through the target's test
modules that import it. `tests/test_propagate.py` gets
`test_shared_common_runtime_cases_change_selects_the_full_default_mode`,
which follows the engine test, for the checklist. `tests/test_areas.py` gets
`test_shared_common_runtime_cases_change`, which follows
`test_shared_engine_cases_change`, for the selector: unit `test_runtime`,
mode `""`, no selection and nothing to prepare. Its coverage test checks
that the map covers the new file.

### D10. The runtime case map

"Runtime cases" in `docs/launcher-test-map.md` is rewritten:

- **Measured at.** The heads in Context, with the inventory counts.
- **Columns.** `| Case | Repositories | Class | Outcome | Shared case |`, as
  in D5, with the comparison's results.
- **Differences.** A list after the table, as in "Session container engine":
  - folded in;
  - kept in each wrapper;
  - dropped harness differences, each with its repositories.
- **The shared module.** The section names
  `tests/common_runtime_cases.py`, which `tests/test_runtime.py` imports,
  and the three `image` cases that `hull-core` keeps.

The shared memory's candidate change and the classes in its summary are
updated by the Coordinator after the merge.

### D11. Verification in the session

- **Selection.** The record keeps what `python3 -I tools/select-tests.py
  main` prints for the change, with its `map sha256`.
- **Units.** The selected modules run through prepared scripts and
  `tools/parallel_tests.py`. Without `HULL_RUNTIME_TESTS`, `test_runtime`
  imports both shared modules and skips.
- **Python 3.9.** Every changed Python file compiles in memory in the cached
  Rocky Linux 9 image `459155a169a0`, with `--network=none`.
- **Disposable wrapper clones.** One clone of each wrapper goes under the
  scratch directory. Each receives `tests/common_runtime_cases.py`,
  `tests/engine_runtime_cases.py`, `tests/sandbox_profile.py`, the
  systemd recipes and the new `tests/test_alignment.py`. Each clone then
  imports both classes and drops its own `SessionEngineTests`. In each:
  - `python3 -I -m unittest tests.test_runtime` imports and skips;
  - a session script prints what the module resolves: the entry, the
    variable names, the image, the configuration paths, the temporary
    storage choice and the cache and scratch directories. These equal the
    wrapper's profile and its own test constants;
  - the D7 check passes in the migrated clone, and fails in an unedited
    clone with both messages.
- **Dry runs.** `tools/propagate.py ../hull-<w> hull-ref-22 HEAD` for the six
  wrappers prints the D8 line for each, because no wrapper imports the
  class. `requirement work` is unchanged: `2`, both `range`, the second
  `different (range)` in `hull-opal` only.
- **Mutations.** Each is applied alone and reverted:
  - the D7 check without the import test, then without the class test;
  - the migration line without the import test, then without the class
    test;
  - the area without its mode, which `test_shared_common_runtime_cases_change`
    must catch.

  Each must fail its test.
- **Real engine.** The runtime image is absent from the session engine. If
  the Runner's session can build `localhost/hull-core:latest`, a scratch
  copy of `tests/run-runtime.sh` runs the selections that need at most two
  running containers:
  - `-k CommonRuntimeTests`;
  - `-k RuntimeTests`.

  The copy uses `--user 1000:1000` and `project_root` set to the checkout,
  as in `share-runtime-cases`. The record lists each case that needs more
  containers, or a Unix launch service, as unavailable in the session.
  `SessionEngineTests` stay unavailable (`newuidmap`). Without the image,
  the mode is unavailable, with its reason.
- **Checks.** `git diff --check`, `tools/render_docs.py --check`,
  `tools/legacy-names.py`, `tools/parity.py check block section`,
  `tools/update-check.py inventory`, the change's strict validation and the
  branch privacy check.

### D12. Branch, commits and records

- **Branch.** `share-common-runtime-tests` in `hull-core`, from `main`
  `4951b49`. No wrapper branch.
- **Commits.**
  1. "Propose share-common-runtime-tests": the planning artifacts.
  2. "Share the common runtime cases": the module, `tests/test_runtime.py`,
     `tests/test_alignment.py` and its tests.
  3. "Name the common runtime case migration in the plan":
     `tools/propagate.py`, `tools/test-areas.json` and their tests.
  4. "Document the shared runtime cases": `docs/launcher-test-map.md`,
     `docs/propagation.md` and `AGENTS.md`.
  5. "Record the share-common-runtime-tests change": `docs/validation.md` and
     the checked boxes in `tasks.md`.
  6. "Check off share-common-runtime-tests tasks": `tasks.md` alone, after the
     scratch removal.
- **`AGENTS.md`.** "Shared and agent-specific files" names
  `tests/common_runtime_cases.py` beside `tests/engine_runtime_cases.py`
  among the shared tests that read the checkout's profile.
- **Record.** At the top of `docs/validation.md`:
  ``## Change `share-common-runtime-tests` (<date of the run>)``. It holds:
  - the inventory and the comparison results;
  - the selector output with its `map sha256`;
  - the unit, compilation, clone, dry-run, mutation and runtime results;
  - the unavailable checks with their reasons, and the follow-up.
- **No `CHANGELOG.md` entry.** Users see no change.

## Risks / Trade-offs

- [A shared case fails on a wrapper image for a reason the reference image
  hides] → The adoption checklist runs the full default mode against each
  image. A wrapper defect is fixed in the wrapper. A defect of the shared
  case is fixed in the reference.
- [A dropped wrapper case held an assertion the shared case lacks] → The
  comparison of D6 runs before the move, and the map lists every difference.
- [A shared case skips in the reference, because the shell profile declares
  no cache, scratch or shared directory] → The skip names the missing value.
  `hull-opal` and `hull-slate` run the case at adoption and on the release
  hosts.
- [The containerized caller case needs a Unix launch service] → It skips
  without one, with the reason. The runners of every product provide one.
- [The reference's cases move their workspace to the native volume] → The
  engine cases made the same move in `share-runtime-cases`, and every
  runner sets `HULL_TEST_STATE_ROOT`.
- [The map goes stale as products change] → It names the heads it was
  measured at, and the adoptions remove the dropped cases.
- [The default mode takes longer in each product] → It runs six more cases
  than the reference ran. After adoption, each wrapper runs fewer cases of
  its own.

## Migration Plan

The change merges to `hull-core` `main` without a tag, and is archived before
`hull-ref-23`. Each `hull-ref-23` adoption then:

1. copies the module and the check;
2. applies the engine and the common migration lines;
3. runs its checklist, which names the full default mode.

To roll back before the merge, delete the branch; after it, revert the
commits. No wrapper edit has to be undone.
