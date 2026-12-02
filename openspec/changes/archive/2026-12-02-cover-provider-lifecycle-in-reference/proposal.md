# Proposal

## Why

The test review of 2026-12-02 found that about 80 % of each wrapper's `tests/test_network_runtime.py` re-runs shared proxy, guard and launcher code with a localhost policy. The wrappers cannot drop those cases yet, because the reference does not cover the launcher in provider mode.

Today the reference runs its provider sessions through `tests/provider_session.py`. That harness drives `network/session.py` directly and copies the container options a launcher adds. It skips the launcher entirely, so it skips:
- the provider qualification gate;
- container naming and creation recovery;
- signal forwarding;
- proxy cleanup.

Its own docstring says that lifecycle "stays covered by each agent wrapper". Five lifecycle tests therefore exist, almost identical, in all five wrappers and nowhere in the reference.

Running the reference's `--network` mode in the working session on 2026-12-02 also found a defect. Since `sandbox-ref-39` the qualification identity includes `launcher/macos/guest.py` (`network/qualification_records.py`). The installations that the runtime tests build by hand do not copy it. Every gate through the reference wrapper therefore fails with `status=qualification-required: [Errno 2] No such file or directory: '.../installed/launcher/macos'`:
- most of the reference's `--network` cases fail;
- the shared `QualificationRuntime` cases of `tests/test_qualification.py` fail the same way.

The contract test that guards that installation checks only the `setup/` modules of the qualified code. The runtime modes were unavailable in the sessions since then, so nobody noticed. The wrappers would inherit the broken shared test with their next adoption.

## What Changes

- **Provider sessions through the fixture launcher.** The reference's network runtime tests run provider sessions through the fixture installation's own launcher (`fixture-agent.sh --container-shell`) after a real provider qualification gate. `tests/provider_session.py` is removed.
- **A test image for the fixture agent.** It derives from the reference runtime image and adds a synthetic `/usr/local/bin/fixture` program. The provider gate runs the profile's agent command (`fixture --version`) under the guard (`network/qualification_runtime.py`), and the reference image has no agent program. A spike in the working session confirmed both the failure without the program and the gate passing with it.
- **One fixture installation per test class**, so a provider gate runs once per identity and its report is reused by later tests.
- **The five wrapper lifecycle cases in the reference**, with the fixture's variables and labels:
  - concurrent policies and signal cleanup;
  - interrupted and failed creation of both roles;
  - a bootstrap failure after proxy setup;
  - stalled proxy cleanup;
  - budgets and lifetime in provider mode with proxy cleanup. This case extends the reference's existing budget and lifetime test instead of adding a second one.
- **Runtime test installations hold the qualified code.** The reference's network runtime installation and the shared qualification runtime installation copy every path of the qualified shared code, instead of a hand-written list. Their contract tests check all of it, not only `setup/`.
- **A map of the wrappers' network runtime cases** in `docs/launcher-test-map.md`. It records which cases the reference now covers and which stay agent-specific (the agent CLI, its TUI or native sandbox, its real policy profiles). Wrappers use it when their adoption perimeter changes.
- **Guidelines and record:**
  - `AGENTS.md` describes how the reference runs provider sessions;
  - the reference row of `docs/network-contract.md` is updated;
  - `docs/validation.md` records the runs under the next reference tag.

  The shared `tests/test_qualification.py` changes, so the change closes with a tag.

Not in this change:
- the wrappers' own suites and their adoption perimeter (change 4);
- agent-mode launches of the fixture program;
- the wrappers' `tests/test_runtime.py`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`: three added requirements:
  - the reference runs provider sessions through the fixture agent's launcher;
  - the reference covers the shared provider lifecycle and maps the wrappers' network runtime cases;
  - runtime test installations hold every qualified file, checked by a contract test.

## Impact

**Changed:**
- `tests/test_network_runtime.py` (reference only);
- `tests/test_qualification.py` (shared: adopted with the tag);
- `tests/provider_session.py` (removed, reference only);
- `AGENTS.md`, `docs/launcher-test-map.md`, `docs/network-contract.md` and `docs/validation.md`.

**Unchanged:**
- production code;
- the fixture profile and fixture agent part (`tests/fixtures/`);
- the other runtime modes.

**Cost:** a provider gate took about 37 s in the working session. Each distinct identity (policy profile, policy content, budgets, CA) needs one. The wrappers pay the same gates five times today.

**Session limits:** the working session's engine uses `cgroupfs` and applies no cgroup limits. The proxy budget and resource-exhaustion cases therefore fail there for that reason, as recorded for earlier tags. The engine-image cases need the engine image in a nested engine. Both are recorded as unavailable in the session.
