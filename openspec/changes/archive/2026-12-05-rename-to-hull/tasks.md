# Tasks

## 1. Legacy-name check

- [x] 1.1 Add `tools/legacy-names.py` as in design D5: the token patterns, the history exclusions (archive, `docs/validation.md`, released `CHANGELOG.md` sections, parity history cells), the deliberate citations by path and token, and the `path:line: token` output with exit status 1 on findings. Add `tests/test_legacy_names.py` with synthetic checkouts covering each token family, each exclusion, a deliberate citation and the same token elsewhere in a cited file, and the `Workspace\sandboxes` path. Map both files in `tools/test-areas.json`. Verify with `python3 -B tools/parallel_tests.py test_legacy_names test_areas`.
- [x] 1.2 Add the `legacy` entry to `tools/propagate.py --checklist` for the target, and cover it in `tests/test_propagate.py`. Verify with `python3 -B tools/parallel_tests.py test_propagate`.

## 2. Reference identity

- [x] 2.1 Rename the reference identity with `git mv sandbox-container.sh hull-core.sh` and `git mv sandbox-container.ps1 hull-core.ps1`. In `agent/profile.json` and `agent/launcher.sh` set:
  - name `hull-core`, wrapper `hull-core.sh`, `display_name` `Hull core`;
  - prefix `HULL_CORE`, labels `io.hull-core`;
  - images `localhost/hull-core`, `localhost/hull-core-egress` and `localhost/hull-core-guard-toolchain`, and state `hull-core-egress`;
  - home `/hull-home`, configuration variable `HULL_CORE_CONFIG_DIR`, configuration home `.config/hull-core` and history file `/hull-home/.config/hull-core/bash_history`;
  - `identifiers` `["hull-core", "hull_core"]`.

  Update the `Containerfile` and `.containerignore` names. Verify with `python3 -B tools/parallel_tests.py test_agent_profile test_alignment test_wrapper test_image_pins` and `bash -n hull-core.sh`.

## 3. Shared components

- [x] 3.1 Apply the D1 map to `launcher/`, `network/`, `setup/` and the shared tests and fixtures, keeping the internal identifiers listed in the design's non-goals. Review the diff file by file. This includes:
  - the `hull` machine, `podman-hull`, `~/.config/hull` and `%LOCALAPPDATA%\hull`;
  - `/hull-home`, `/opt/hull-egress`, `/run/hull-egress`, `/tmp/hull-runtime`, `hull-egress-guard` and the `hull-engine` names;
  - `hull-toolchains`, `hull-mirrors`, `.hull-mirrors.json` and the share marker;
  - the `HULL_*` shared variables and markers;
  - the `--hull-*` options in parsing, help and messages.

  Verify with `bash -n` on every changed shell script and `HULL_TEST_TMPDIR=<workspace scratch> python3 -B tools/parallel_tests.py`. Record failures caused by the session (such as `AF_UNIX` denial) against the same run on `main` before the change.
- [x] 3.2 Change `NEUTRAL_ENV_PREFIXES` to `HULL_` (design D3). Add tests showing that a recipe setting `HULL_AMBER_NETWORK` or `HULL_TEST_TMPDIR` is rejected as protected. Add a launcher test showing that `--container-setup` reaches the session command unchanged and starts no launcher action. Verify with `python3 -B tools/parallel_tests.py test_toolchains test_agent_profile test_launcher`.

## 4. Harness metadata and documentation templates

- [x] 4.1 Extend `network/agent_profile.py` with the optional `harness` object (`name`, `vendor`), required when `auth` declares a method. Give the fixture `agent` profile a synthetic harness. Cover the missing, malformed and absent cases in `tests/test_agent_profile.py`. Verify with `python3 -B tools/parallel_tests.py test_agent_profile test_alignment`.
- [x] 4.2 Add the `TITLE`, `HARNESS_DESCRIPTION` and `AFFILIATION_NOTICE` values to `tools/render_docs.py`. Update `docs/templates/*.md.tmpl`: product title, description and notice in the README, and D1 names everywhere. Regenerate the README and the six guides. Cover a profile with and without harness metadata in `tests/test_render_docs.py`. Verify with `python3 -I tools/render_docs.py --check` and `python3 -B tools/parallel_tests.py test_render_docs`.

## 5. Tools, contracts and guidance

- [x] 5.1 Apply the D1 map and design D6 to `tools/`: the `propagate.py` manifest sibling line, messages and commit text; `adoption-run.sh` (`HULL_ADOPTION_*`); `mirror-validate.sh` and `mirror-validate.ps1` (`HULL_MIRROR_VALIDATE_*`); `windows-validate.ps1`; `powershell.sh`; `shellcheck.sh`. Move the test siblings in `tests/test_propagate.py` and `tests/test_adoption_run.py` to `hull-amber` and `hull-core`. Verify with `python3 -B tools/parallel_tests.py test_propagate test_adoption_run test_areas test_select_tests` and `bash -n` on the changed scripts.
- [x] 5.2 Apply the D1 map to `docs/*.md`, `network/README.md` and `AGENTS.md`. Leave `docs/validation.md` as history, apart from a new section for this change.
  - In `docs/network-contract.md`, change the reference row label to `Hull core (reference)` and move only the contract adoption cells; leave the history cells as they are.
  - In `docs/propagation.md`, describe the `hull-ref-N` tags, the adoption from a release tag created before the rename, and the identity steps a wrapper adds to its first `hull-ref-1` adoption (workspace change group 4, including `harness`).

  Verify with `python3 -I tools/legacy-names.py` and `git diff --check`.
- [x] 5.3 Replace the old release and checkout names in the `## Purpose` of `openspec/specs/mirror-validation/spec.md` directly, since a delta cannot change a Purpose. Verify with `openspec validate --specs` and `python3 -I tools/legacy-names.py`, which reports only the main specs still waiting for this change's deltas.

## 6. Validation in the working session

- [x] 6.1 Run what `python3 -I tools/select-tests.py --full` prints, in parallel subagents where the checks are independent. Use `HULL_TEST_TMPDIR` on workspace scratch. Record in `docs/validation.md`, under a section for this change:
  - the selection and its `map sha256`;
  - the unit, lint and check results;
  - the runner modes the session supports;
  - the Rocky Linux 9 wrapper and setup cases when available;
  - each unavailable check with its reason, compared with `main` where failures are environmental.

  Verify `git diff --check`, `python3 -I tools/render_docs.py --check` and `openspec validate rename-to-hull --strict`.

## Follow-up after closure

- On WSL and on the native Linux host, every runner mode of `hull-ref-1` in full.
- On Windows PowerShell 5.1, `tools/windows-validate.ps1` and a first `hull-core.ps1 --hull-install`.
- On Apple Silicon, a first `--hull-setup` creating the `hull` machine, and a session.

## Workflow follow-up

- Synchronize the deltas, then archive, commit and merge this change. Then run the legacy-name check on the merged checkout: it passes once the main specs carry the synced names.
- Tag `hull-ref-1` on the merge commit and update the reference parity row (workspace change, task 3.3).
