## ADDED Requirements

### Requirement: Reference runs provider sessions through the fixture agent's launcher
The reference's network runtime tests SHALL run provider sessions through the fixture installation's own launcher, after a real provider qualification gate of that installation. The session image SHALL derive from the reference runtime image and add a synthetic agent program. No test SHALL start a provider session without the launcher.

#### Scenario: Provider session in the reference
- **WHEN** the reference's `--network` mode runs a provider case
- **THEN** the fixture installation's launcher starts the session, its gate report for that identity exists, and no harness builds the agent container's options

#### Scenario: Gate reused within a run
- **WHEN** two provider cases of one run use the same identity
- **THEN** the gate runs once, and the second case reuses its report

### Requirement: Reference covers the shared provider lifecycle
The reference's network runtime tests SHALL cover the provider lifecycle shared by every wrapper: creation recovery, signal forwarding, concurrent sessions, budgets and lifetime, and proxy cleanup. `docs/launcher-test-map.md` SHALL map each case of the wrappers' network runtime suites to the reference case that covers it, or mark it agent-specific.

#### Scenario: Lifecycle case once for every wrapper
- **WHEN** a provider lifecycle case uses only the shared launcher, session helper, proxy and guard with a localhost policy
- **THEN** it runs in the reference with the fixture profile, and the map names the wrapper cases it covers

#### Scenario: Agent-specific network case
- **WHEN** a wrapper's network runtime case depends on the agent's CLI, its TUI or native sandbox, or its real policy profiles
- **THEN** the map lists it as staying in that wrapper

### Requirement: Runtime test installations hold every qualified file
An installation that a runtime test builds for a qualification gate SHALL contain every path of the qualified shared code, except the guard, which it takes from the test's own guard build. A contract test SHALL fail, naming the path, when such an installation misses one.

#### Scenario: New file joins the qualified code
- **WHEN** a change adds a path to the qualified shared code
- **THEN** the runtime test installations copy it without a hand-written list change, and the contract tests pass

#### Scenario: Hand-written list misses a qualified file
- **WHEN** a runtime test installation omits `launcher/macos/guest.py`
- **THEN** its contract test fails naming `launcher/macos/guest.py`, before any gate runs
