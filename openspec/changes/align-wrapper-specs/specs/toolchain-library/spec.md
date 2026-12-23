## MODIFIED Requirements

### Requirement: Agent variables are declared in the profile

The agent profile SHALL be able to declare the variables and variable prefixes that the agent reads, as an optional list. The profile loader SHALL reject an entry that is not a valid variable name or prefix, a duplicate, or an entry that names a neutral protected variable. A profile without the list SHALL keep only the neutral and derived protection.

#### Scenario: Valid declaration

- **WHEN** a profile declares `FIXTURE_AGENT_` and `DISABLE_TELEMETRY`
- **THEN** the profile loads, and both are profile variables for the toolchain library

#### Scenario: Invalid declaration

- **WHEN** a profile declares an entry with a lowercase name, a space, a duplicate, or `PATH`
- **THEN** the profile loader fails naming the field

### Requirement: Self-describing library for the agent
The library SHALL generate `toolchains.md` and `index.json`, with a manifest and `env.sh` per toolchain. `toolchains.md` SHALL state usage rules (read-only toolchains, no self-installation, ask the operator for missing ones), summarize mirror client settings (`GOPROXY`, `PIP_INDEX_URL`, `npm_config_registry`, `MAVEN_ARGS`, `cargo.toml`), and list each toolchain's version, commands, environment, dependencies, mirror profiles, notes, `env.sh`, verified base, and images.

#### Scenario: One instruction is enough
- **WHEN** an agent is told only to read `/toolchains/toolchains.md`
- **THEN** that file gives it the installed toolchains and the exact command form `. /toolchains/<name>/env.sh && <command>`

#### Scenario: env.sh sets the toolchain environment
- **WHEN** a session runs `. /toolchains/<name>/env.sh`
- **THEN** that session has the environment of each required toolchain, then the toolchain's own `PATH` entries first and its environment variables set

#### Scenario: Notes reach the agent
- **WHEN** a recipe has notes, such as setting `GOTMPDIR` under the workspace for `go test`
- **THEN** `toolchains.md` shows them in that toolchain's entry

#### Scenario: Mirror client guidance reaches the agent
- **WHEN** an agent reads `/toolchains/toolchains.md` in a mirror-enabled session
- **THEN** the guide and installed toolchain entries identify the declared mirror profile names and client settings (such as `cargo --config /opt/hull-egress/client/cargo.toml` and automatic `GOPROXY`/`GOSUMDB`, `MAVEN_ARGS`, `PIP_INDEX_URL`, and `npm_config_registry`)

#### Scenario: Images listed for the agent
- **WHEN** the library holds a toolchain with images
- **THEN** `toolchains.md` lists each image's pinned reference with an example `podman run` command, states that every session has a container engine unless the operator started it without one, in which case `CONTAINER_HOST` is unset, and states that images added during a session are available at once

### Requirement: Session variables are protected from toolchains

A toolchain SHALL NOT set a variable owned by the session or a wrapper. Profile variables are the running wrapper's prefix, config, bypass, credential, and declared agent variables; neutral protected variables apply in every wrapper, including TLS/OpenSSL, Git execution/config, Python, and shell-hook controls (`NODE_TLS_REJECT_UNAUTHORIZED`, `OPENSSL_CONF`, `GIT_*`, `PYTHONUSERBASE`, `PYTHONINSPECT`, `PROMPT_COMMAND`, `CDPATH`). `add` SHALL reject both.

#### Scenario: Other session variables stay protected

- **WHEN** a recipe sets `HOME`, `PATH`, an `LD_` variable, a proxy or CA variable, `NODE_TLS_REJECT_UNAUTHORIZED`, `OPENSSL_CONF`, `GIT_SSH_COMMAND`, `PROMPT_COMMAND`, the profile's configuration variable, or a variable with the wrapper's or the `HULL_` prefix
- **THEN** `add` fails naming the variable as protected

#### Scenario: Agent variable in a recipe

- **WHEN** a recipe sets a variable that the profile declares as an agent variable, or one that starts with a declared agent prefix, for example `FIXTURE_AGENT_MODEL` with the shared fixture profile
- **THEN** `add` fails naming the variable as protected, and the library is unchanged

#### Scenario: XDG variable in a recipe

- **WHEN** a recipe sets `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_STATE_HOME`, `XDG_RUNTIME_DIR` or another `XDG_` variable
- **THEN** `add` fails naming the variable as protected, and the library is unchanged

#### Scenario: Bus variable in a recipe

- **WHEN** a recipe sets `DBUS_SESSION_BUS_ADDRESS`
- **THEN** `add` fails naming the variable as protected in every wrapper, and the library is unchanged

#### Scenario: XDG variable in an existing index

- **WHEN** the library index lists a default toolchain with an `XDG_` variable
- **THEN** `launch-env` fails with an invalid-environment error, and the session does not start with that variable

#### Scenario: Another wrapper's variable in the shared index

- **WHEN** the shared index lists a default toolchain that sets a variable protected only by the current wrapper's profile, for example its credential or an agent variable, because another wrapper installed it
- **THEN** `launch-env` succeeds without that variable, still emits the toolchain's `PATH` entries and other variables, and prints one warning naming the toolchain and the variable

#### Scenario: Wrapper state location kept

- **WHEN** a wrapper places its state with XDG variables, and default toolchains are installed
- **THEN** new sessions keep the wrapper's XDG values

#### Scenario: Product setting in a recipe

- **WHEN** a recipe sets a variable with the shared `HULL_` prefix, including another product's setting such as a sibling wrapper's network variable
- **THEN** `add` fails naming the variable as protected, and the library is unchanged
