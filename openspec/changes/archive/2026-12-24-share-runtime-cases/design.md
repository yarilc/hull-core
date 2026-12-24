# Design

## Context

- **Where the cases live.** `SessionEngineTests` is a class of each product's own `tests/test_runtime.py`. The default runner mode of `tests/run-runtime.sh` discovers only `test_runtime.py`. `tools/test-areas.json` selects the class with `-k SessionEngineTests` when engine inputs change: in `hull-core` through `tools/select-tests.py`, and in an adoption through `tools/propagate.py`. The checklist uses that selection only when the target's `tests/test_runtime.py` matches `(?m)^class SessionEngineTests\b`. Otherwise it names the full default mode.
- **What the reference's cases need.** They need the entry script, the variable names `<PREFIX>_IMAGE`, `_ENGINE_IMAGE`, `_NETWORK`, `_MAINTENANCE`, `_STATE_DIR`, `_ENGINE`, `_TOOLCHAINS`, `_TOOLCHAINS_DIR` and `_PIDS_LIMIT`, the agent and engine images, `setup/toolchains.py` and `--hull-shell`. Every product shares the shell option. The other values are profile data, or come from the shared launcher and setup. The engine label `hull-engine.owner` and the launcher notices are neutral.
- **The precedent.** `tests/test_qualification.py` is a shared test that runs the checkout's own wrapper. It reads `REAL_ROOT`, `REAL_PROFILE`, `REAL_WRAPPER` and `real_env()` from `tests/sandbox_profile.py`. `tests/test_alignment.py` allows only the modules in its `REAL_READERS` list to use those names.
- **Samples.** The Alpine engine sample is pinned in a `DEFAULT_SAMPLES` table, copied in five wrappers' `tests/test_runtime.py` with the same digests. `tools/update-inputs.json` declares the copies. The systemd sample recipes `tests/systemd-sample.<arch>.Containerfile` exist only in `hull-core`. `hull-quartz` and `hull-slate` skip their systemd case unless `HULL_TEST_SYSTEMD_SAMPLE` is set. `hull-opal`'s runner passes no sample variable.
- **Sessions cannot run the cases.** Since `hull-ref-21`, every session starts its container engine, and inside an agent session that engine stops at `newuidmap`. `SessionEngineTests` therefore run only on WSL, on the macOS Podman Machine or on another native host (shared memory, `session-environment.md`, "Runner modes").
- **Range of `hull-ref-23`.** `launcher/engine/containers.conf` changed since `hull-ref-22` (`align-nested-task-limit`). Every `hull-ref-23` adoption checklist therefore already names `-k SessionEngineTests` or the full default mode.

## Goals / Non-Goals

**Goals:**
- One text of the session engine runtime cases, run by every product against its own image, with no change to runner modes, host runs or selection names.
- A check in every product's CI that fails when a product defines its own engine cases again.
- An adoption plan that says what each wrapper must edit, and a pin inventory that stays readable at every step.
- A map of the `RuntimeTests` cases that a later change can act on without measuring again.

**Non-Goals:**
- Moving, rewriting or deleting a `RuntimeTests` case. A wrapper keeps the helpers its own `RuntimeTests` use.
- Running the shared cases against a wrapper image in this change: the adoptions' checklists and the host runs do that.
- Sharing `tests/run-runtime.sh`, which stays per wrapper.

## Decisions

### D1. Perimeter

The user decided on 2026-12-24 that this change shares the session engine cases and only maps the `RuntimeTests` cases. A `RuntimeTests` case often has profile-driven expectations, such as storage classes, shared directories or the home layout. Sharing such cases needs a judgment for each one, and that work would delay `hull-ref-23`. The map (D9) records that judgment. The shared memory lists the follow-up as a candidate change.

### D2. One imported module: `tests/engine_runtime_cases.py`

The user chose this model on 2026-12-24. The module defines `SessionEngineTests`, its helpers and the sample pins. Each `tests/test_runtime.py` imports the class on a line of its own:

```python
from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)
```

- **No `test_` prefix.** Unit discovery (`tools/parallel_tests.py`) does not load the module a second time. The modes map of `tools/test-areas.json` needs no new key.
- **Nothing else changes.** The default runner mode and `-k SessionEngineTests` run the class through `test_runtime.py` as before. So do the selections of `tools/test-areas.json`, the checklists and `tools/release-run.sh` and `tools/adoption-run.sh`.
- **Name.** It names what the module holds. A later change that shares `RuntimeTests` cases can add a module of its own, beside this one.

Alternatives:
- **A shared test module with its own `--engine` runner mode.** The separation is cleaner. But it edits every wrapper's runner, the modes map, the checklist, the selector tests and the host-run expectations, and it adds a mode that the release hosts must run.
- **Per-wrapper copies with a name check.** A check that each copy defines the listed cases would find a missing case. It would not find a copy whose text drifted, which is the other half of the problem.

### D3. What the module reads

The module takes from `tests/sandbox_profile.py`:
- `REAL_ROOT`;
- `REAL_PROFILE`: the agent image, and the engine image `<agent>-engine`;
- `REAL_WRAPPER`;
- `real_env()`: every variable listed in Context.

It sets the image defaults as `test_qualification.py` does: the profile's variable if set, else `REAL_PROFILE.image(role, 'latest')`. The module joins `REAL_READERS` in `tests/test_alignment.py`, and it joins `SHARED_TESTS` as a literal entry, so the identifier scan covers it.

Harness settings stay neutral (spec "Shared session engine runtime cases", scenario "Harness settings are neutral"):
- `HULL_RUNTIME_TESTS` enables the class;
- `HULL_TEST_STATE_ROOT` holds the native volumes and the workspace root;
- `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` override the samples;
- without `HULL_TEST_STATE_ROOT`, the workspace root is `REAL_ROOT / '.test-state'`.

The workspace root follows `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, a D4 fold that removes the assumption of a writable checkout. Every product's runner sets `HULL_TEST_STATE_ROOT`, so in a runner the cases' workspace lies on the native volume, `hull-core` included. Before this change, the reference's cases kept it in the checkout's `.test-state`.

The entry runs as `bash <entry>`, which does not depend on the file's mode bit. `CONTAINER_HOST` and `XDG_RUNTIME_DIR` are forwarded when set. `hull-quartz` forwards both, and forwarding an unset value is a no-op. The module imports `agent_budgets` from `REAL_ROOT / 'network'`, as `test_runtime.py` does today.

### D4. The ten cases, with the wrappers' additions folded in

The module holds the reference's ten cases. Their behavior does not change: only the names of D3 replace the `hull-core` literals. Before the move, each wrapper's class is compared with the reference's class, after the product names are replaced, as the proposal's comparison did. Each difference is resolved by one rule:
- **Folded in.** An assertion on shared behavior that the reference lacks. An example is `hull-quartz`'s `test ! -S /run/podman/podman.sock`: no host socket in a session (`container-isolation`).
- **Folded in.** A harness difference that removes a host assumption without weakening a case, such as resolving the temporary base path, or passing the session environment to the engine listing.
- **Dropped.** A difference tied to an agent or to one wrapper's harness, such as `PI_TEST_ROOT`, or an older text of the same case.

The "Session container engine" section of `docs/launcher-test-map.md` names the module and lists each wrapper difference with its outcome. So a wrapper that later replaces its class with the import loses no coverage.

### D5. Helpers, pins and recipes

- **Moved to the module:**
  - the constants `DEFAULT_SAMPLES`, `SAMPLE`, `SYSTEMD_SAMPLE`, `INELIGIBLE` and `LIMIT_PROBE`;
  - the functions `systemd_sample()`, `engine_budgets()` and `start_crowd()`;
  - the class.
- **`hull-core`'s `tests/test_runtime.py`** imports the helpers that its `RuntimeTests` use: `engine_budgets` and `start_crowd`. It no longer defines them.
- **The systemd recipes** join `SHARED_TESTS`, so `systemd_sample()` builds the same image in every product. A wrapper without a recipe would skip the case, and `tools/adoption-run.sh` counts only a skip whose reason starts with `prepare` as an image left unprepared. Sharing the recipes makes every product's case either run or report `prepare` for its pinned base.
- **The release-host pull script** in `docs/propagation.md` reads the Alpine sample from the module.

### D6. The pin inventory follows each adoption

`tools/update-inputs.json` must match what each checkout holds. `python3 -I tools/update-check.py inventory` exits 1 on a stale location, or on a pin that no location reads.

- **In this change:** `hull-core`'s three `tests/test_runtime.py` locations of the Alpine sample (`x86_64`, `aarch64`, `arm64`) move to `tests/engine_runtime_cases.py`, with the same patterns. The owner stays `hull-core`.
- **After each wrapper's `hull-ref-23` adoption merges:** a `hull-core` commit moves that wrapper's Alpine locations from `tests/test_runtime.py` to the module. It also adds the wrapper's copies of the two systemd recipe locations. For `hull-opal`, it adds both kinds of locations, because `hull-opal` has none today. `inventory` then passes for that wrapper again.

This follows the `ADOPTION_PENDING` precedent: the reference made a step of its own after `hull-amber`'s adoption.

**Alternative:** declare the end state for all seven repositories now. `inventory` would then fail for six wrappers until each of them adopts. Every update check in that window would report gaps that are not defects.

### D7. The checkout check

A new check in the shared `tests/test_alignment.py` parses the checkout's `tests/test_runtime.py` with `ast`. It passes only when the module imports `SessionEngineTests` from `engine_runtime_cases` at module level, and defines no class named `SessionEngineTests`. Its failure names `tests/test_runtime.py`. A mutation test on a temporary copy makes the check fail twice: once when the import goes, once when a class of that name is added. `test_checkout_profile_reader_is_detected` does the same for its own check.

The check reaches a wrapper with `hull-ref-23`. The same adoption replaces the wrapper's class (D8), so wrapper CI turns it on green.

### D8. Adoption

- **Migration lines.** `migration_notes()` in `tools/propagate.py` gains the two lines of the spec "Plan names the engine case migration":
  - `tests/test_runtime.py`: replace the own `SessionEngineTests`, and the helpers and sample pins that only it used, with the import of D2;
  - `tests/run-runtime.sh`: pass `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` to the runner container, as the reference's runner does.

  The runner test looks for both names in the runner text. `tests/test_propagate.py` covers a target with its own class (`hull-amber`'s form), a target without the cases or overrides (`hull-opal`'s form), and a migrated target.
- **Engine selection.** The `runtime-engine` selection of the `engine` area matches either form: `(?m)^(?:class SessionEngineTests\b|from engine_runtime_cases import .*\bSessionEngineTests\b)`. A checklist is computed after the apply, when a migrated wrapper imports the class. Accepting the definition keeps today's result for a wrapper that has not migrated yet.
- **Changes to the module.** A changed `tests/engine_runtime_cases.py` selects the full default mode (spec "Checklist commands for each changed component", scenario "Shared engine cases changed"). The checklist reaches it through the importers of a changed helper. The selector reaches it through the module's own area, because `tools/areas.py` resolves importers' modes only for a helper outside every area. That area carries no selection. A selection would need both tools to prefer an area's selection over an importer's full mode, which is a tool change this perimeter does not need.
- **Procedure.** `docs/propagation.md` gets "First adoption with the shared engine cases", next to the other first-adoption sections. It covers:
  - the two edits;
  - that `-k SessionEngineTests` is unavailable in a session and runs with `tools/adoption-run.sh` on a host;
  - the reference's inventory commit of D6.
- **`test-areas.json`.** A new area, `engine-runtime-cases`, maps the module:
  - units `test_runtime`, for the import, and `test_update_check`, for the pins;
  - mode `""`;
  - the `engine` image to prepare.

  The recipes keep their `systemd-sample` area.

### D9. The runtime case map

A new section "Runtime cases" of `docs/launcher-test-map.md` follows "Network runtime cases":

```text
| Case | Repositories | Class | Covered by |
```

- **Repositories.** The map's letters, plus `R` for Rovo Dev (`hull-opal`): S `hull-core`, C `hull-amber`, X `hull-jade`, A `hull-cobalt`, O `hull-slate`, P `hull-quartz`, R `hull-opal`.
- **Measured at.** The section names the commits it was measured at: `hull-core` at this change's base, and each wrapper at its `main` that pins `hull-ref-22`.
- **Classes.** Each case is classed by reading its body:
  - `shared`: behavior of the shared launcher, setup or engine, with expectations independent of the agent and of profile values;
  - `shared (profile)`: shared behavior whose expected paths, modes or variables come from profile values, such as state modes, `shared_dirs`, cache and scratch directories, the home or the configuration variable;
  - `image`: the repository's own `Containerfile`, `.containerignore`, packages or entrypoint, including the reference's Bash contract;
  - `agent`: the agent CLI, its authentication, its own state or its options.
- **Covered by.** The reference case that runs the same behavior, or `none`.

A scratch script under `.scratch/share-runtime-cases/` lists the 74 case names and their repositories with `ast`. It is removed once the table is written. The shared memory's candidate change cites the section.

### D10. Verification in the session

- **Selection.** The record keeps what `python3 -I tools/select-tests.py` prints for the change, with its `map sha256`.
- **Units.** `test_alignment`, `test_propagate`, `test_areas`, `test_update_check` and `test_runtime` run through `tools/parallel_tests.py`. Without `HULL_RUNTIME_TESTS`, `test_runtime` imports the module and skips.
- **Inventory.** `python3 -I tools/update-check.py inventory` passes, because the wrappers' locations are unchanged (D6).
- **Python 3.9.** The selector's `py39` entry compiles the changed Python files in the cached Rocky Linux 9 image, with `--network=none`. Without that image, the record lists the check as unavailable.
- **Disposable wrapper clones.** One clone of each wrapper goes under `.scratch/share-runtime-cases/`. Each receives the module, the recipes and the new `tests/test_alignment.py`, and its class is replaced by the import. In each clone:
  - `python3 -I -m unittest tests.test_runtime` imports the module and skips;
  - `HULL_RUNTIME_TESTS=1 … -k SessionEngineTests` skips in `setUpClass` with `prepare localhost/<name>-engine:latest in the engine first`. That proves the profile-driven image name;
  - the alignment check passes, and fails in the clone left unedited;
  - the entry script, the variable names and the image defaults that the module resolves equal the constants of the wrapper's own `tests/test_runtime.py`.

  Each clone is removed after the record.
- **Dry runs.** `tools/propagate.py ../<wrapper> hull-ref-22 HEAD` runs as a dry run for each wrapper. It prints the D8 migration lines: one line for each wrapper with a class, and two for `hull-opal` and any other wrapper whose runner lacks the overrides. Each wrapper's requirement work equals that of the same dry run from `main`, because no product spec changes.
- **Mutations.** Mutations of the D7 check and of each migration line, applied one at a time, each fail their tests and are reverted.
- **Runner modes.** The selector names the default mode, because `tests/test_runtime.py` changes. When the session engine lacks its images, follow the "Runner modes" practice: ask the user for an unrestricted session and build the runtime image there. Then run the `RuntimeTests` cases that use the moved helpers (`test_process_rlimit_counts_per_container`) and the selections that fit two containers. `-k SessionEngineTests` stays unavailable in the session (`newuidmap`), and the record says so.
- **After closure.** `SessionEngineTests` run with the full modes of the next product release's host runs, and with each wrapper's `tools/adoption-run.sh` for `hull-ref-23`. Both are already listed in the shared memory's open items.

### D11. Rollout

The change merges to `hull-core` `main` without a tag, as design D9 of `check-wrapper-spec-alignment` decided. Its archive comes before `hull-ref-23`, then the gate of design D8 of that change runs on the commit to tag. Each `hull-ref-23` adoption then:
1. copies the module, the recipes and the check;
2. applies the migration lines;
3. runs its checklist, which names `-k SessionEngineTests` or the full default mode;
4. is followed by the reference's inventory commit for that wrapper.

No product spec changes, so no wrapper's `openspec/reference-exceptions.json` entry goes stale.

## Risks / Trade-offs

- **[A shared case fails on a wrapper image for a reason the reference image hides, such as a missing tool]** → The adoption checklist and the host runs run the cases against each image. A product defect is fixed in that wrapper. A defect of the shared case is fixed in the reference, through the continuous cycle.
- **[The four cases new to the wrappers first run on a real engine only on the hosts]** → In the session, the clones prove that each wrapper resolves the right names and images (D10). The host runs are listed as pending in the record.
- **[The reference's own cases move their workspace from the checkout to the native volume (D3)]** → The runners of `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` already place their cases' workspace on the native volume. The host runs of the next product release run the reference's cases with the new root, and a failure there is fixed in the reference.
- **[A wrapper copy held an assertion the reference lacked, and the import drops it]** → D4 folds such assertions in before the move, and the map lists each difference.
- **[The reference's inventory commit after an adoption is forgotten]** → `update-check inventory` exits 1 on the stale location and on the undeclared pin. The adoption section and the shared memory's `hull-ref-23` sequence name the step.
- **[A change to the module runs the full default mode in each adoption]** → It is the same cost as any change to `tests/test_runtime.py` today (D8).
- **[Importing `tests/sandbox_profile.py` builds a fixture root at import]** → `test_qualification.py` already pays this cost. Only `test_runtime.py` imports the module.
- **[The map goes stale as products change their `RuntimeTests`]** → It names the commits it was measured at. The later change measures again before it moves a case.
