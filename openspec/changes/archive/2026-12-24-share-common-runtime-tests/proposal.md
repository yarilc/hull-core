# Proposal

## Why

`share-runtime-cases` shared the session engine runtime cases and mapped the
`RuntimeTests` cases, but moved none of them. The map
(`docs/launcher-test-map.md`, "Runtime cases") lists 74 case names across the
seven repositories. Most of them test the shared launcher, setup or storage
behavior, and the wrappers hold them as hand-made copies that drift:

- the same behavior lives under different names, for example
  `test_lifetime_limit`, `test_native_lifetime_timeout` and
  `test_session_lifetime_limit_and_early_exit`;
- some wrapper copies check shared behavior that the reference never checks,
  such as the single ownership label, a stopped container under the
  workspace prefix, a containerized caller, or the profile's guest cache and
  scratch directories. Several of them are `Covered by: none` in the map;
- the reference's own cases run only against `hull-core`'s image, so no
  wrapper image runs them as written.

The shared memory's candidate change asks to judge and move these cases
before the next product release. Landing the change before `hull-ref-23`
lets each wrapper adopt the shared engine cases and the shared runtime cases
in one adoption.

## What Changes

- **Shared runtime cases.** A new shared module,
  `tests/common_runtime_cases.py`, defines `CommonRuntimeTests`:
  - the reference's cases of shared behavior, with their expectations taken
    from the checkout's real profile;
  - six cases folded in from wrapper copies that test shared behavior the
    reference lacks;
  - the wrapper assertions on shared behavior that the reference cases lack.

  Each product's `tests/test_runtime.py` imports the class on its own line,
  so the default runner mode runs it with no runner change.
- **Reference test module.** `hull-core`'s `tests/test_runtime.py` imports the
  class. Its own `RuntimeTests` keep only its image cases: the build context,
  the image smoke script, which also checks that no agent CLI is installed,
  and the Bash entrypoint's arguments and status.
- **Checkout check.** The shared `tests/test_alignment.py` fails when
  `tests/test_runtime.py` does not import `CommonRuntimeTests` from the shared
  module, or defines a class of that name. The module joins the shared tests
  that may read the checkout's profile.
- **Adoption.** The adoption plan prints a `migration:` line while a target
  lacks the import or defines the class. `docs/propagation.md` gets "First
  adoption with the shared runtime cases": import the class, remove the cases
  that the map marks as dropped, and keep the `image` and `agent` cases.
- **Test selection.** `tools/test-areas.json` maps the module to the full
  default runtime mode.
- **Runtime case map.** "Runtime cases" in `docs/launcher-test-map.md` is
  measured again at the current heads. Each case gets its outcome: moved,
  folded in, dropped as covered, or kept in the product. Each covered case
  names its `CommonRuntimeTests` method, and each folded wrapper difference
  is listed.
- **Records.** `AGENTS.md` names the module among the shared tests that read
  the real profile. `docs/validation.md` gets the change record.
- **No tag and no wrapper edit.** The wrappers receive the module and the
  check with `hull-ref-23`. Each adoption then imports the class and removes
  its dropped cases.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`:
  - "Shared mechanics tests use a fixed fixture profile" admits the common
    runtime cases among the shared tests that launch the checkout's wrapper
    with its real profile;
  - "Checklist commands for each changed component" gets a scenario for a
    changed shared runtime case module;
  - "Runtime case map" records each case's outcome and its shared case;
  - new requirements: the shared common runtime cases, and the plan's
    migration line for them.

`reference-propagation` is a `family` capability in `tools/spec-classes.json`,
so the wrappers' spec alignment does not change.

## Impact

- **`hull-core`:**
  - code: `tests/common_runtime_cases.py` (new, shared),
    `tests/test_runtime.py`, `tests/test_alignment.py` (shared),
    `tools/propagate.py` and `tools/test-areas.json`;
  - tests: `tests/test_alignment.py`, `tests/test_propagate.py` and
    `tests/test_areas.py`, as their cases require;
  - documents: `docs/launcher-test-map.md`, `docs/propagation.md`,
    `AGENTS.md` and `docs/validation.md`;
  - specs: `openspec/specs/reference-propagation/spec.md` at the archive.
- **Wrappers:** no edit in this change. Each `hull-ref-23` adoption copies
  the module and the check, imports the class, removes the dropped cases and
  keeps its `image` and `agent` cases. Its checklist then runs the shared
  cases against the wrapper's own image.
- **Unchanged:** the runner modes and `tests/run-runtime.sh`, the profile
  schema, every `Containerfile`, `tools/update-inputs.json` (the module holds
  no pinned input), and the product specs.
- **Out of scope:**
  - the network and setup runtime cases;
  - a plan line for each wrapper case to remove;
  - the toolchain kits.
