# product-naming Specification

## Purpose

Define the names, prefixes and namespaces under which the hull launcher family presents itself to operators, hosts and sessions, and limit third-party brand names to what working with each harness requires.

## Requirements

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

### Requirement: One name per product

Each product SHALL use its name for its repository, checkout directory, entry scripts (`<name>.sh` and `<name>.ps1`), managed command and installation directories on Linux, macOS and Windows.

#### Scenario: Managed command after setup

- **WHEN** an operator completes setup of the Claude Code wrapper on Linux
- **THEN** the managed command is `~/.local/bin/hull-amber` and the protected installation lives under `~/.local/lib/hull-amber`

#### Scenario: Windows installation

- **WHEN** an operator runs `.\hull-slate.ps1 --hull-install`
- **THEN** the managed command is installed under `%LOCALAPPDATA%\Programs\hull-slate`

### Requirement: Sibling checkout names

The reference tools, the wrapper tests and the toolchain repositories SHALL find sibling checkouts by the product names.

#### Scenario: Reference checkout

- **WHEN** the reference propagation tool, a wrapper's reference-copy test or a toolchain script looks for the reference checkout
- **THEN** it uses the sibling directory `hull-core`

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

### Requirement: Wrapper-owned variables

Variables that a wrapper defines for itself SHALL use its environment prefix. This includes the approval-bypass variable `HULL_<SUFFIX>_YOLO` and any configuration-directory override that the harness does not define.

#### Scenario: Approval bypass owned by the wrapper

- **WHEN** an operator enables Claude Code's permission bypass through the wrapper
- **THEN** the variable is `HULL_AMBER_YOLO`, and `CLAUDE_YOLO` has no effect

### Requirement: Identifier scan coverage

Each product profile's `identifiers` SHALL list its name and the underscore form of its name (for example `hull-amber` and `hull_amber`). They SHALL NOT list a bare color word.

#### Scenario: Product name in a shared file

- **WHEN** a shared file names `hull-amber` or `HULL_AMBER`
- **THEN** the shared identifier scan of every repository reports it

### Requirement: Wrapper options

Options that the launcher handles itself SHALL use the `--hull-` prefix, for example `--hull-setup`, `--hull-advanced-setup`, `--hull-help`, `--hull-build`, `--hull-shell`, `--hull-git-worktree`, `--hull-toolchain`, `--hull-mirror`, `--hull-qualify` and `--hull-install`. The launcher SHALL give `--container-*` arguments no special meaning.

#### Scenario: Setup option

- **WHEN** an operator runs `hull-core --hull-setup`
- **THEN** guided setup runs

#### Scenario: Old option name

- **WHEN** an operator runs `hull-amber --container-setup`
- **THEN** no setup runs, and the argument is handled like any other argument for the session

### Requirement: Shared host names

Host names that the whole family shares SHALL use `hull`:

- the dedicated Podman Machine `hull`;
- host-backed wrapper data in `~/.config/hull` (on Windows, `%USERPROFILE%\.config\hull`), and Windows machine state in `%LOCALAPPDATA%\hull`;
- the operator libraries `hull-toolchains` and `hull-mirrors`, and the workspace selection file `.hull-mirrors.json`;
- the macOS share marker `.hull-macos-share-<token>`.

#### Scenario: Machine on macOS

- **WHEN** setup prepares the desktop machine on Apple Silicon
- **THEN** it creates or reuses the Podman Machine `hull` and persists wrapper data under `~/.config/hull/`

#### Scenario: Mirror selection file

- **WHEN** a workspace contains `.hull-mirrors.json`
- **THEN** mirror and provider sessions read their profile selection from it, and `.sandbox-mirrors.json` is ignored

### Requirement: Session paths

Every wrapper's session home SHALL be `/hull-home`. The in-container egress paths SHALL be `/opt/hull-egress`, `/run/hull-egress` and `/tmp/hull-runtime`. The guard SHALL be `hull-egress-guard`, and the private engine's files SHALL use `hull-engine`.

#### Scenario: Session home

- **WHEN** a hull-amber session starts
- **THEN** `HOME` is `/hull-home` and Claude Code's configuration is at `/hull-home/.claude`

### Requirement: Shared variables

Shared variables SHALL use the `HULL_` prefix, for example `HULL_TEST_TMPDIR`. No shared variable SHALL start with a product prefix such as `HULL_CORE_` or `HULL_AMBER_`. Toolchains SHALL NOT set variables with the `HULL_` prefix.

#### Scenario: Toolchain sets a family variable

- **WHEN** a toolchain recipe sets `HULL_AMBER_NETWORK` or `HULL_TEST_TMPDIR`
- **THEN** the variable is left out of the session and the launcher reports it

### Requirement: Release tags

The reference release tags SHALL be annotated tags named `hull-ref-N` in `hull-core`, starting at `hull-ref-1`. Wrapper reference manifests, adoption tools, parity tables and validation records SHALL name `hull-ref-N` tags for adoptions made after the rename. Existing `sandbox-ref-N` tags SHALL remain as history.

#### Scenario: First adoption after the rename

- **WHEN** a wrapper adopts the first renamed reference release
- **THEN** its reference manifest pins `hull-ref-1` and the parity row reads `Adopted hull-ref-1`

### Requirement: Third-party names limited to interoperation

A product SHALL use a third-party harness or vendor name only where working with that harness requires it, or to describe what the product runs:

- the harness command;
- the harness's own variables, configuration directories and protected variables;
- provider hosts and policy profiles;
- descriptive text such as "runs Claude Code".

Product names, images, labels, paths and wrapper-owned variables SHALL use the hull name.

#### Scenario: Harness configuration stays native

- **WHEN** hull-amber mounts the operator's Claude Code configuration
- **THEN** the configuration directory stays `.claude` and `CLAUDE_CONFIG_DIR` keeps its Claude Code meaning

### Requirement: Product titles and non-affiliation notice

Each product's README and guides SHALL use the product name as their title. Each wrapper's README SHALL state that the product is independent and not affiliated with or endorsed by the harness vendor.

#### Scenario: README title

- **WHEN** an operator opens the hull-slate README
- **THEN** the title names hull-slate, the text describes it as a launcher for OpenCode, and a notice states that it is not affiliated with or endorsed by Anomaly Innovations, Inc., the company behind OpenCode, or its affiliates

### Requirement: No compatibility with the old names

The family SHALL NOT keep aliases, fallbacks or migrations for the old names. Launchers, setup and tools SHALL neither read nor modify old installations, state, Podman Machines or variables.

#### Scenario: Old installation left alone

- **WHEN** an operator who used `claude-container` runs `hull-amber --hull-setup` for the first time
- **THEN** setup prepares a new installation, machine and state under the hull names and leaves the old ones unchanged

### Requirement: Legacy-name check

Each repository SHALL have a check that fails when one of its current-state files names an old product, prefix, option, path or tag. History stays out of the check: commits, archived and active OpenSpec changes, the workspace history, dated validation records, released changelog entries and the parity table, whose adoption cells name each repository's current pin. An old name cited on purpose SHALL pass only on the lines that the check lists as citations of that name.

#### Scenario: Old name reintroduced

- **WHEN** a change adds `SANDBOX_CONTAINER_NETWORK` or `sandbox-ref-` to a current-state file
- **THEN** the repository's legacy-name check fails and names the file and line

#### Scenario: Naming spec cites the old names

- **WHEN** the check scans hull-core's `product-naming` spec, whose scenarios name old variables, images, options and tags to say that they have no effect or remain as history
- **THEN** the check passes on those cited lines
- **AND** the same old name added to another line of the spec makes the check fail on that line

#### Scenario: Workspace history keeps the old names

- **WHEN** the check scans `hull-core`, whose `openspec/workspace-history/` holds the archived `rename-to-hull` change that names the old products on purpose
- **THEN** the check passes on every file under `openspec/workspace-history/`
- **AND** the same old name added to a current-state file still makes the check fail
