# Proposal

## Why

The launcher reserves a session's name with `podman create`. When create fails, it decides the cause by looking up the name.

During the `cover-provider-lifecycle-in-reference` validation, two parallel suites created `project-0`. One session's create failed on the name, and the other session's container was removed before the lookup. The launcher found the name absent, took the failure for an unrelated one, and exited with status 125 (`launcher/core.sh:1846-1863`). The `container-launcher` spec asks for naming collisions to be retried within a bound, so this is a defect, recorded under `sandbox-ref-53`.

It matters more now: `AGENTS.md` asks agents to run independent checks in parallel, and every runtime suite names its workspace `project`, so parallel suites compete for the same names on one engine.

## What Changes

- **Released names are retried once.** Create can fail without publishing a container ID while the engine then reports the name absent (`container exists` exits 1). In that case the launcher creates the same name once more, within its 20 attempts.
  - A second failure with the name still absent is reported with that attempt's diagnostics and status.
  - A name that now holds another session's container advances the index, as today.
  - A name that holds this session's container is an `owned_collision`, as today.
- **Lookup failures are not releases.** A lookup that times out or that the engine answers with an error still reports the create failure without a retry.
- **The name removed between the lookups.** When the name exists at the existence lookup but its ownership lookup fails, the existence lookup runs once more. A name absent then counts as released.
- **Runtime suites run in parallel on one engine.** The reference's `tests/test_runtime.py`, `tests/test_network_runtime.py` and `tests/test_qualification.py` name each run's workspace with a random suffix, such as `project-3f9a1c`. Their checks of remaining containers and engines follow that name (`test_runtime.py:254` and `:701`), so a parallel run's containers no longer fail them.
- **Records.**
  - `docs/launcher-contract.md`: the name-reservation row.
  - `docs/propagation.md`: the first adoption's migration list gains the unique workspace name for the wrappers' own runtime suites.
  - `docs/validation.md`: the tag's section, which resolves the `sandbox-ref-53` follow-up on the race.
- **Tag.** `launcher/core.sh`, `tests/fake_podman.py`, `tests/test_launcher.py` and `tests/test_qualification.py` are shared, so the change closes with the tag `sandbox-ref-54`.

Not in this change:
- Matching Podman's error text. The decision rests on the engine's state alone.
- Changing the `<workspace>-<index>` naming scheme.
- Editing the wrappers' own runtime suites. Their next adoption does it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-launcher`: a new requirement retries a name released before the launcher's lookup once, and keeps lookup failures and repeated failures as reported create failures.
- `change-validation`: a new requirement lets the reference's runtime suites run in parallel on one engine. Each run names its workspace uniquely and checks only its own containers.

## Impact

**Changed:**
- `launcher/core.sh`: the create loop's failure branch;
- `tests/fake_podman.py`: a released collision, a name removed between the lookups, and an existence lookup that fails;
- `tests/test_launcher.py`: the new cases, and the unrelated-failure case, which now creates twice;
- `tests/test_runtime.py`, `tests/test_network_runtime.py` and `tests/test_qualification.py`: the workspace names and the checks that follow them;
- `docs/launcher-contract.md`, `docs/propagation.md` and `docs/validation.md`.

**Unchanged:**
- an unrelated create failure keeps its message and status, and costs one more create of the same name;
- the wrappers adopt the launcher fix with `sandbox-ref-54`, and the unique workspace names in their own suites at their first adoption.
