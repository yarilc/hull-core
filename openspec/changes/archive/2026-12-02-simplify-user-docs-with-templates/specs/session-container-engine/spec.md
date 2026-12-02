# Spec Delta

## MODIFIED Requirements

### Requirement: Engine documentation
`docs/toolchains.md` (linked from `README.md`) SHALL describe:
- when a session has an engine, its endpoint and how images reach it;
- its storage lifecycle, budgets and hardening exceptions;
- that a session with an engine sees the host's `/sys` read-only;
- systemd containers and explicit nested limits: the engines where they work, the delegation exception, and what a test cannot exercise on an engine without controllers.

#### Scenario: Operator reads the documentation
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it shows how to add an image toolchain and run it from a session, and lists the engine's limits and exceptions

#### Scenario: Systemd containers documented
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it shows how to run a systemd image from a session, names the platforms where it works, and states that resource-control unit settings have no effect on an engine without controllers
