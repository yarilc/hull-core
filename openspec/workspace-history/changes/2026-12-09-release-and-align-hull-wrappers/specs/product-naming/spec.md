# Product Naming Delta

## MODIFIED Requirements

### Requirement: Family and product names

The family SHALL be named hull (Hardened Unprivileged Landlock Launcher). Its products SHALL be:

- `hull-core`, the reference shell and source of the shared components
- `hull-amber`, the Claude Code wrapper
- `hull-jade`, the Codex wrapper
- `hull-cobalt`, the Antigravity wrapper
- `hull-opal`, the Atlassian Rovo Dev CLI wrapper
- `hull-slate`, the OpenCode wrapper
- `hull-quartz`, the Pi wrapper

#### Scenario: Product list

- **WHEN** an operator lists the family's repositories
- **THEN** they are `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`

### Requirement: Product identifier prefixes

Each product SHALL derive these identifiers from its name:

- environment prefix `HULL_<SUFFIX>`, where the suffix is `CORE`, `AMBER`, `JADE`, `COBALT`, `OPAL`, `SLATE` or `QUARTZ`
- label namespace `io.<name>`
- images `localhost/<name>`, `localhost/<name>-egress`, `localhost/<name>-guard-toolchain` and `localhost/<name>-engine`
- installation state name `<name>-egress`

#### Scenario: Wrapper settings

- **WHEN** an operator selects the network mode of the Codex wrapper
- **THEN** the variable is `HULL_JADE_NETWORK`, and `CODEX_CONTAINER_NETWORK` has no effect

#### Scenario: Agent image

- **WHEN** hull-amber builds its agent image
- **THEN** the image is `localhost/hull-amber`, not `localhost/claude-code`

#### Scenario: Opal identifiers

- **WHEN** an operator inspects the Rovo Dev wrapper profile
- **THEN** it uses `HULL_OPAL`, `io.hull-opal`, the `localhost/hull-opal` image namespace and the `hull-opal-egress` state name
