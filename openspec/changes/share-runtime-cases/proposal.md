# Proposal

## Why

The session container engine is shared code: the same `launcher/engine/` files and launcher core run in every product. Its runtime cases are not shared. On 2026-12-24 each `SessionEngineTests` class was compared with the reference's, which holds ten cases:

| Repository | Cases | Missing |
| --- | --- | --- |
| `hull-amber`, `hull-cobalt`, `hull-jade` | 4 | 6 |
| `hull-quartz`, `hull-slate` | 6 | 4 |
| `hull-opal` | no class | 10 |

- Four cases are in no wrapper: `test_no_engine_when_disabled`, `test_first_image_added_during_a_session`, `test_exec_sessions_release_their_engine_tasks` and `test_engine_without_the_library`. No wrapper case checks four behaviors against a real engine: the cleanup of finished exec sessions, a session started with `<PREFIX>_ENGINE=0`, an engine without the library, and the first image added during a session.
- `test_systemd_runs_in_nested_containers` and `test_engine_cgroup_delegation_in_sessions` are only in `hull-quartz` and `hull-slate`. The second case carries the assertion of `align-nested-task-limit` that `hull-ref-23` brings to every wrapper.
- The wrapper copies also drift in their text. `hull-quartz` asserts that no host socket is present, which the reference does not. It also reads an agent-named root variable and skips the systemd case unless an override is set.

The cause is the same as for the specs that `check-wrapper-spec-alignment` fixed: the cases are copied by hand, and no check sees a case that a copy lacks. Each case runs `--hull-shell`, which every product shares, and reads only values that the profile declares. One module can therefore serve all seven products, against each product's own image.

The wrappers' `RuntimeTests` classes drift too: 74 case names across the seven repositories, of which only four appear in six of them. Many cover shared behavior under other names. Sharing them needs a case-by-case judgment. On 2026-12-24 the user chose to map them in this change and leave the move to a later change.

`hull-ref-23` carries this change (design D9 of `check-wrapper-spec-alignment`), so the change must be archived before that tag.

## What Changes

- **Shared engine cases.** A new shared module, `tests/engine_runtime_cases.py`, defines `SessionEngineTests` with the reference's ten cases. It also defines their helpers and the engine sample pins. It takes the wrapper, its variables and its images from the checkout's real profile, as the qualification runtime tests do. Each product's `tests/test_runtime.py` imports the class, so the default runner mode and `-k SessionEngineTests` run it with no runner change. Assertions that a wrapper copy adds on shared behavior are folded into the shared cases.
- **Shared samples.** The systemd sample recipes `tests/systemd-sample.x86_64.Containerfile` and `tests/systemd-sample.aarch64.Containerfile` join the shared test set. A wrapper's systemd case then builds its sample offline, as the reference's does.
- **Reference test module.** `hull-core`'s `tests/test_runtime.py` imports the class and the helpers its `RuntimeTests` use, instead of defining them.
- **Checkout check.** A new check in the shared `tests/test_alignment.py` fails when `tests/test_runtime.py` does not import `SessionEngineTests` from the shared module, or defines a class of that name itself. The module joins the shared tests that may read the checkout's profile.
- **Adoption.** The adoption plan prints a `migration:` line while a target's `tests/test_runtime.py` keeps its own engine cases. It prints another while its runner does not pass the `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` overrides. The checklist's engine selection matches a test module that imports the shared class. `docs/propagation.md` gets a "First adoption with the shared engine cases" section, with the reference's inventory step that follows each adoption.
- **Pin inventory.** `tools/update-inputs.json` moves `hull-core`'s Alpine sample locations from `tests/test_runtime.py` to the shared module. Each wrapper's locations move after its own adoption.
- **Test selection.** `tools/test-areas.json` maps the shared module, and the release-host pull script reads the Alpine sample from it.
- **Runtime case map.** A new section of `docs/launcher-test-map.md` classifies every `RuntimeTests` case of the seven repositories, as `shared`, `shared (profile)`, `image` or `agent`. It names the reference case that covers the same behavior, and the tag each repository was measured at. No `RuntimeTests` case moves. The "Session container engine" section names the shared module.
- **Records.** The change record in `docs/validation.md`; in the shared memory, the candidate change that shares the `RuntimeTests` cases, and the `hull-ref-23` sequence.
- **No tag and no wrapper edit.** The wrappers receive the module, the recipes and the check with `hull-ref-23`. Each adoption replaces the wrapper's own class with the import.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`:
  - "Shared mechanics tests use a fixed fixture profile" admits the session engine runtime cases among the shared tests that launch the checkout's wrapper with its real profile;
  - "Checklist commands for each changed component": its engine scenarios name a test module that imports the shared engine cases;
  - new requirements: the shared session engine runtime cases, the adoption's migration of a wrapper's own engine cases, and the runtime case map.
- `upstream-update-check`: in "One inventory of pinned inputs", the scenario "One release pinned in several forms" names the shared module as the location of the Alpine sample pins.

## Impact

- **`hull-core`:**
  - code: `tests/engine_runtime_cases.py` (new, shared), `tests/test_runtime.py`, `tests/test_alignment.py` (shared), `tools/propagate.py`, `tools/test-areas.json` and `tools/update-inputs.json`;
  - tests: `tests/test_alignment.py`, `tests/test_propagate.py`, `tests/test_areas.py` and `tests/test_update_check.py`, as their cases require;
  - documents: `docs/launcher-test-map.md`, `docs/propagation.md`, `AGENTS.md`, `docs/validation.md` and the shared memory;
  - specs: `openspec/specs/` at the archive.
- **Wrappers:** no edit in this change. Each `hull-ref-23` adoption copies the module, the recipes and the check, and replaces its own `SessionEngineTests` with the import. `hull-opal` gains the class, and its runner passes the sample overrides. The adoption checklist then runs the shared cases against the wrapper's own image.
- **Product specs:** none change. No `openspec/reference-exceptions.json` entry goes stale.
- **Out of scope:**
  - moving or rewriting any `RuntimeTests`, network runtime or setup runtime case;
  - the `--network` engine case `test_offline_session_engine_has_no_external_path`, which `docs/launcher-test-map.md` already assigns to the reference;
  - a new runner mode;
  - the toolchain kits.
