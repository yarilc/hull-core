# Proposal

## Why

The runner modes of the `hull-ref-20` adoptions, on 2026-12-19, found three groups of defects. Each one also fails on `main` before the adoption.

- **`hull-core` shared setup.** `setup/setup.py:263` writes `PROFILE.shared_dirs or ('no other')`. `('no other')` is a string, not a tuple. So when a profile has no `shared_dirs`, advanced setup prints "shared n, o,  , o, t, h, e, r configuration". Five of the seven products declare no `shared_dirs`: `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade` and `hull-quartz`. The fixture profile of the shared tests declares one, so no test saw it.
- **`hull-opal` runtime tests** (record "Adoption of `hull-ref-20`"):
  - unauthenticated `hull-opal --version` exits 1 at ACLI's login request;
  - the runtime image's `HULL_OPAL_CONFIG_DIR` reaches `test_runtime.py` through the runner;
  - `test_owned_cleanup_leaves_no_session` counts the runner's own container.
- **`hull-quartz` runtime tests** (record "Adoption of `hull-ref-20`"):
  - `test_setup_runtime.py` answers `n` to a `yes`/`no` prompt and waits until the PTY times out;
  - `test_build_context_excludes_sensitive_and_unknown_inputs` fails under the image's `pipefail` shell.

The two wrappers' runtime modes cannot pass until these are fixed, and the release and adoption host runs that are still pending would find the same failures.

## What Changes

- **`hull-core` setup.** The state mode explanation names the profile's shared directories, or says that no other directory is shared. The fallback becomes a one-element tuple. `tests/test_setup.py` covers a profile with shared directories and one without.
- **`hull-opal` runtime tests:**
  - The credential-free cases stop expecting unauthenticated `--version` to succeed. Without a login, the application path ends at ACLI's local login gate, which the spike of 2026-12-18 recorded for every `acli rovodev` command. The cases assert that gate, and take the ACLI version from `acli --version` in shell mode.
  - `test_runtime.py` and `test_network_runtime.py` drop the inherited `HULL_OPAL_*`, `ATLASSIAN_*` and `ACLI_*` variables before they set their own.
  - The cleanup case runs a short session, then counts only containers that carry the wrapper's session label and the project's name prefix.
  - `docs/rovo-dev.md` states that an unauthenticated application command stops at ACLI's login request, and that `--hull-version` prints the wrapper version.
- **`hull-quartz` runtime tests.** The sign-in prompt gets `no`. The build context check asserts the relay's exit status and exact message without a pipeline, so it no longer depends on the build's shell.
- **Records.** `hull-core` `docs/validation.md` records the change, and each wrapper's adoption record closes its follow-up line. The shared memory closes the "`hull-ref-20` adoption defects" item.
- **No new reference tag.** The `setup/setup.py` fix reaches the wrappers with the next `hull-ref-*`, which already waits for the user's request. The wrapper fixes are in their own files.
- **Local only.** Each repository commits and merges locally. The user pushes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup`: a new requirement, "State mode explanation names the shared directories". Before the state question, advanced setup names each shared directory of the profile, or says that it shares no other directory.

The wrapper fixes change test expectations and test environments only. No wrapper requirement changes, so no wrapper OpenSpec change is needed, as in `fix-wrapper-image-pin-tests`.

## Impact

- **`hull-core`:**
  - `setup/setup.py` and `tests/test_setup.py`, both shared;
  - `docs/validation.md` and the shared memory;
  - `openspec/specs/container-setup/spec.md` at the archive.
- **`hull-opal`:** `tests/test_runtime.py`, `tests/test_network_runtime.py`, `tests/test_setup_runtime.py`, `docs/rovo-dev.md` and `docs/validation.md`.
- **`hull-quartz`:** `tests/test_setup_runtime.py`, `tests/test_runtime.py` and `docs/validation.md`.
- **Other wrappers:** none in this change. They get the shared fix with their next adoption.
- **Out of scope:**
  - the runner modes that need more than two containers at once, which stay host follow-up;
  - the macOS runtime harness defects listed in the shared memory;
  - a move from ACLI to the Teamwork Graph CLI.
