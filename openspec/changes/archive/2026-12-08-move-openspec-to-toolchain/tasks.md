# Tasks

## 1. Remove OpenSpec from the Reference Image and Profile

- [x] 1.1 In `Containerfile`:
  - remove `ARG OPENSPEC_VERSION`, the `NODE_EXTRA_CA_CERTS` export and the `npm install` step;
  - keep the base digest, the Debian bootstrap and the package list unchanged;
  - update the header comment.

  Update `tests/test_image_pins.py`, so the recipe must contain no `npm install` and no `OPENSPEC_VERSION`, while the base digest and HTTPS rules still apply. Update `tests/image-smoke.sh` and `tests/test_runtime.py`, so they assert that `openspec` is absent instead of checking its version. Verify with `python3 -B tools/parallel_tests.py test_image_pins` and `bash -n tests/image-smoke.sh`.
- [x] 1.2 Remove `.config/openspec` from `agent/profile.json` `shared_dirs` and from `AGENT_SHARED_DIRS` in `agent/launcher.sh`. Reword `agent/policies/default.json` `tested.node` as the base image runtime, without OpenSpec. Rename the fixture shared directory in `tests/fixtures/agent/` and `tests/fixtures/shell-agent/` to `.config/fixture-shared`, and update the shared tests that use it (`tests/test_launcher.py`, `tests/test_wrapper.py`, `tests/test_setup.py`). Verify with `python3 -B tools/parallel_tests.py test_launcher test_wrapper test_setup test_alignment test_agent_profile`.

## 2. Recipe Schema 3, State Validation and the Check Command

- [x] 2.1 Add schema 3 to `setup/toolchains.py`:
  - `state` is accepted only in schema 3 and not for image-only recipes;
  - the path shape rules and the allowed prefixes;
  - any other schema value is rejected by name.

  Keep schema 1 and 2 behavior unchanged. Verify with new `tests/test_toolchains.py` cases for every accepted and rejected shape in the `toolchain-state` "Recipes declare state paths" scenarios and for the unknown schema.
- [x] 2.2 Add the family reserved-path table as a shared JSON file in `setup/`. It lists the configuration directory, `shared_dirs` and possible `agent_mounts` destinations of all six products, as in the design's table, with hull-core and hull-amber already without `.config/openspec`. Add one state validator that checks a recipe against:
  - `.config/hull-*`;
  - the table;
  - the installed library, ignoring the toolchain being replaced.

  The validator returns every conflict with its owner. Add a reference test that compares the table with each sibling checkout's `agent/profile.json` and `agent/launcher.sh` `agent_mount_specs`, and skips missing siblings with a message. Register the file and the test in `tools/test-areas.json` and `SHARED_CODE`. Verify with `python3 -B tools/parallel_tests.py test_toolchains test_areas test_alignment`.
- [x] 2.3 Add `--hull-toolchain check <recipe.json>`. It validates offline, without creating a library, taking the lock, fetching or starting a container. It prints every problem and exits non-zero on any. Make `add` run the same validation before any fetch, print declared state paths after installation, and keep the recipe's schema and `state` in host snapshots, so `restore` reproduces them. Verify with `tests/test_toolchains.py` cases for:
  - a clean recipe;
  - a cross-product conflict (`.cache/opencode`);
  - an unreachable URL that is never fetched;
  - `add` refusing a conflict before fetching;
  - a schema 3 snapshot and restore round trip.
- [x] 2.4 Forward `check` through `launcher/core.sh` dispatch, the macOS entry (`launcher/macos/entry.py`) and the Windows entry (`launcher/windows/core.ps1`), with Windows drive-path translation as for `add`. Add `check` to the help template. Verify with `tests/test_launcher.py` dispatch cases, `tests/test_macos_launcher.py`, `bash tools/powershell.sh .`, `bash tools/shellcheck.sh .` and `python3 -I tools/render_docs.py --check`.

## 3. State Mounts and Launch-Time Conflicts

- [x] 3.1 Extend `toolchains.py launch-env` with `state` lines, one per declared path of every installed toolchain, giving the toolchain, its version, the snapshot path and the home-relative path. Verify with `tests/test_toolchains.py` cases for default and non-default toolchains, and for no output with an empty library.
- [x] 3.2 In `launcher/core.sh`, before the engine starts:
  - check every state path against `AGENT_CONFIG_HOME`, `AGENT_SHARED_DIRS` and the `agent_mounts` destinations of this launch;
  - on any conflict, stop with one prefixed error that gives everything the `toolchain-state` "Conflict errors are self-explanatory" requirement lists, for every conflict, and create no state directory.

  Verify with `tests/test_launcher.py` cases for a shared-directory conflict, an optional hook mount conflict, two conflicts in one error, no container created, and stderr without shell errors or tracebacks.
- [x] 3.3 In `launcher/core.sh`, mount the state directories:
  - **Shared mode:** create each `<area>/<toolchain>/<path>` privately, with ownership, privacy, symlink and label checks, mount it read/write at `/hull-home/<path>` and add it to `writable_state`. `<area>` is `$HOME/.config/hull-toolchain-state`, or `<host_root>/shared/.config/hull-toolchain-state`.
  - **Isolated mode:** add no mounts, and run the containment check on the paths.
  - **Read-only mode:** mount existing directories `:ro` and skip missing ones.
  - **`HULL_CORE_TOOLCHAINS=0`:** add no mounts.

  Verify with `tests/test_launcher.py` cases for each state mode, the host-root layout, an unsafe existing directory and the disabled library. Also verify with a `tests/test_runtime.py` case in which data written to a state path in one session is read in the next.
- [x] 3.4 Confirm that `remove` and a replacing `add` never touch state directories. Verify with `tests/test_toolchains.py` cases for remove-and-re-add keeping a marker file.

## 4. Documentation

- [x] 4.1 Update the docs:
  - `docs/templates/toolchains.md.tmpl`: schema 3, the `state` field and its allowed and reserved paths, the host layout per platform, the behavior in each state mode, the `check` command for kit authors, the conflict error and its remedies under a stable anchor, data retention and manual deletion, the OpenSpec toolchain from `openspec-toolchain` in the repository table, and the state of toolchains added during a session;
  - the README, security, macOS and Windows templates: remove the `.config/openspec` examples and the claim that the image bundles OpenSpec;
  - `docs/setup.md` and `docs/launcher-contract.md`: toolchain state replaces the OpenSpec shared directory.

  Regenerate with `python3 -I tools/render_docs.py`. Verify with `python3 -I tools/render_docs.py --check` and `python3 -B tools/parallel_tests.py test_render_docs`.
- [x] 4.2 Update `AGENTS.md`:
  - the `Containerfile` bullet no longer names a pinned OpenSpec CLI;
  - the Security section keeps the configuration directory as the default shared state, without host OpenSpec configuration;
  - add the rule that toolchain state never overlaps wrapper paths.

  Add an Unreleased `CHANGELOG.md` entry with the two **BREAKING** items: OpenSpec removed from the image, and host `~/.config/openspec` no longer shared. The entry must also give the migration: register the OpenSpec toolchain, and copy configuration by hand if wanted. Update `docs/propagation.md`: the adoption of this release removes OpenSpec from each wrapper's `Containerfile` and image tests, and removes `.config/openspec` from hull-amber's `shared_dirs` in the same adoption. Verify with `python3 -I tools/legacy-names.py .` and `git diff --check`.

## 5. Integration Verification

- [x] 5.1 Verify how a `hull-ref-*` wrapper without schema 3 support reads a library whose `index.json` and manifests contain a schema 3 toolchain with `state`. Run the previous tag's `launch-env` against such a library. If it fails, keep the field out of the parts older code reads, and add a `tests/test_toolchains.py` case for the compatible layout. Record the finding in `docs/validation.md`.
- [x] 5.2 Build the image with `HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build` and run `bash tests/image-smoke.sh` and `bash tests/run-runtime.sh`. Then add a local schema 3 test recipe that declares `.config/openspec` and check across two sessions that data written there persists and that `/hull-home/.config/openspec` is not mounted from the host's `~/.config/openspec`. Record each result, or its unavailability with the reason, in `docs/validation.md`.
- [x] 5.3 Run what `python3 -I tools/select-tests.py` prints for the changed files, with independent checks in parallel subagents. Also run `git diff --check`, `python3 -I tools/legacy-names.py .`, `openspec validate move-openspec-to-toolchain --strict` and `python3 -B tools/parallel_tests.py` with `HULL_TEST_TMPDIR` on the workspace mount. Record the selection output, its `map sha256` and every result or unavailable check in `docs/validation.md`, and confirm zero failures caused by the change.

## Workflow follow-up

- Archive the change in `hull-core` once implemented and verified.
- Tag a new `hull-ref-*` release and propagate the shared files to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` with `tools/propagate.py` (dry run first, then `--apply`). Each adoption removes OpenSpec from the wrapper's `Containerfile` and image tests. The hull-amber adoption also removes `.config/openspec` from its profile and launcher.
- After the hull-amber adoption, remove the `ADOPTION_PENDING` entry for hull-amber's `.config/openspec` from `tests/test_alignment.py` in `hull-core`; the family table test fails in the reference until it is removed.
- Create the `openspec-toolchain` kit in its own repository and change. It uses pinned Node.js from nodejs.org, a reproducible local `npm ci --ignore-scripts` bundle with `bin/openspec`, two schema 3 recipes with `default: true`, `OPENSPEC_NO_UPDATE_CHECK=1` and state for `.config/openspec`, `.local/share/openspec` and `.local/state/openspec`, and kit tests that run `--hull-toolchain check` on every generated recipe.
- Update the workspace specs in a separate change: `shared-runtime-base` (OpenSpec is no longer a pinned image input) and `product-naming` (`hull-toolchain-state` is a family host name).
- Open a future change to review the remaining differences between wrappers, such as their inconsistent persistent shared directories.

## Follow-up after closure

- Host runner modes on WSL and on the native Linux host for the release tag.
- `tools/windows-validate.ps1` on Windows PowerShell 5.1 for the forwarded `check` subcommand.
- macOS and Windows Podman Machine sessions checking that toolchain state persists under `<host_root>/shared/.config/hull-toolchain-state` after the machine is recreated.
