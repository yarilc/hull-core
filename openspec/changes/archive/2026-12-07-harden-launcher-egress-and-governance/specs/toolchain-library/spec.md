# toolchain-library Spec Delta

## MODIFIED Requirements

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

- **WHEN** a recipe sets a variable with the shared `HULL_` prefix, including another product's setting such as `HULL_AMBER_NETWORK`
- **THEN** `add` fails naming the variable as protected, and the library is unchanged

### Requirement: Operator recipes outside writable mounts
`add` SHALL refuse recipes inside writable mounts of `cwd` (workspace, worktree parent, state dirs) using case-aware `same_or_inside`, reading inputs with `O_NOFOLLOW | O_NONBLOCK`, `RECIPE_MAX_BYTES`, `st_nlink == 1`, duplicate-key rejection, and owner/non-group-other-writable (`0o022`, accepting `0o644`) checks. Management commands SHALL also reject a library inside `cwd`. SHA-256-pinned local archives stay exempt from the workspace check.

#### Scenario: Recipe written in the workspace
- **WHEN** the operator runs `--hull-toolchain add tools/java.json` from a project directory that contains that file (including via differing case on WSL drvfs or a hardlink outside the workspace)
- **THEN** `add` fails naming the recipe as unsafe or inside the workspace, fetches nothing, and the library is unchanged

#### Scenario: Recipe kept by the operator
- **WHEN** the recipe is a `0o644` regular file in `~/recipes` owned by the operator with `st_nlink == 1` and the operator runs `add ~/recipes/java.json` from a project directory
- **THEN** `add` proceeds

#### Scenario: Saved worktree scope
- **WHEN** setup saved the worktree scope and the recipe is in a sibling of the current project
- **THEN** `add` refuses it, because sessions started from the project mount the parent

#### Scenario: Local archive in the workspace
- **WHEN** a recipe kept outside the workspace names a local archive inside it
- **THEN** `add` accepts the archive if its SHA-256 matches the recipe

#### Scenario: Library path inside current workspace refused on management commands
- **WHEN** `<P>_TOOLCHAINS_DIR` points inside the current working directory during `add`, `remove`, `restore`, `verify`, or `list`
- **THEN** the command refuses the library path before creating or modifying files
