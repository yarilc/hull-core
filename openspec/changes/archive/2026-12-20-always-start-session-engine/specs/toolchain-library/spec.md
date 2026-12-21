# Spec Delta

## MODIFIED Requirements

### Requirement: Self-describing library for the agent
The library SHALL generate `toolchains.md` and `index.json`, with a manifest and `env.sh` per toolchain. `toolchains.md` SHALL state usage rules (read-only toolchains, no self-installation, ask the operator for missing ones), summarize mirror client settings (`GOPROXY`, `PIP_INDEX_URL`, `npm_config_registry`, `MAVEN_ARGS`, `cargo.toml`), and list each toolchain's version, commands, environment, dependencies, mirror profiles, notes, `env.sh`, verified base, and images.

#### Scenario: One instruction is enough
- **WHEN** an agent is told only to read `/toolchains/toolchains.md`
- **THEN** that file gives it the installed toolchains and the exact command form `. /toolchains/<name>/env.sh && <command>`

#### Scenario: env.sh sets the toolchain environment
- **WHEN** a session runs `. /toolchains/<name>/env.sh`
- **THEN** that shell has the environment of each required toolchain, then the toolchain's own `PATH` entries first and its environment variables set

#### Scenario: Notes reach the agent
- **WHEN** a recipe has notes, such as setting `GOTMPDIR` under the workspace for `go test`
- **THEN** `toolchains.md` shows them in that toolchain's entry

#### Scenario: Mirror client guidance reaches the agent
- **WHEN** an agent reads `/toolchains/toolchains.md` in a mirror-enabled session
- **THEN** the guide and installed toolchain entries identify the declared mirror profile names and client settings (such as `cargo --config /opt/hull-egress/client/cargo.toml` and automatic `GOPROXY`/`GOSUMDB`, `MAVEN_ARGS`, `PIP_INDEX_URL`, and `npm_config_registry`)

#### Scenario: Images listed for the agent
- **WHEN** the library holds a toolchain with images
- **THEN** `toolchains.md` lists each image's pinned reference with an example `podman run` command, states that every session has a container engine unless the operator started it without one, in which case `CONTAINER_HOST` is unset, and states that images added during a session are available at once

### Requirement: Image removal waits for idle engines
`remove`, or an `add` that replaces a toolchain, SHALL delete images from the store only while no session engine reads it. Otherwise it SHALL fail, naming those sessions and stating that every open session of any Hull wrapper reads the store unless it was started without an engine or without the library, so they must all be closed first. The library SHALL stay unchanged. A change that deletes no image SHALL proceed while engines run.

#### Scenario: Remove while a session engine runs
- **WHEN** the operator removes an image toolchain while a session with an engine that reads the store is running
- **THEN** the command fails naming that session, states that every open session must be closed before images can be deleted, and states that the library is unchanged
- **AND** the toolchain and its images remain

#### Scenario: Remove with no engine running
- **WHEN** the operator removes an image toolchain and no session engine is running
- **THEN** the toolchain and the images no other toolchain lists are deleted, and the index is regenerated

#### Scenario: Engines that do not read the store
- **WHEN** the operator removes an image toolchain and the only open sessions were started with `HULL_CORE_ENGINE=0` or `HULL_CORE_TOOLCHAINS=0`
- **THEN** the toolchain and the images no other toolchain lists are deleted, and the index is regenerated

#### Scenario: Add while a session engine runs
- **WHEN** the operator adds a new image toolchain while sessions with engines run
- **THEN** the command succeeds, and the running engines can use the new images
