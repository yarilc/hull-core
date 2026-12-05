# Spec Delta

## MODIFIED Requirements

### Requirement: Supported launch contexts
The wrapper SHALL support local Podman and an explicit same-host absolute Unix `CONTAINER_HOST` with a socket pathname beyond `/`. It SHALL reject named connections, TCP/SSH endpoints, implicit remote contexts, and pathless Unix endpoints; malformed explicit endpoints SHALL fail before any engine query. Documentation SHALL require bind sources and build paths to exist at their original absolute host paths.

#### Scenario: Explicit same-host Unix service
- **WHEN** the wrapper runs inside a container using an explicit Unix service endpoint on the same host
- **THEN** it supports launch after engine verification and preserves absolute bind paths

#### Scenario: Unsupported context
- **WHEN** `CONTAINER_CONNECTION` is nonempty, `CONTAINER_HOST` uses TCP/SSH, or the engine reports remote operation without an explicit Unix endpoint
- **THEN** startup fails before image operations with supported-context guidance

#### Scenario: Unix endpoint lacks a socket pathname
- **WHEN** `CONTAINER_HOST` is `unix://`, `unix:///`, or names only slash characters after the scheme
- **THEN** startup fails with an absolute socket-path diagnostic before querying Podman or performing image operations
- **AND** the rejection applies whether or not the session would get a container engine

#### Scenario: Relative Unix endpoint
- **WHEN** `CONTAINER_HOST` is a Unix endpoint with a relative path
- **THEN** startup fails before querying Podman with guidance to use an absolute socket pathname

#### Scenario: Help ignores invalid launch configuration
- **WHEN** `--hull-help` is requested with a pathless Unix endpoint
- **THEN** help succeeds without contacting an engine or creating state

### Requirement: Transparent invocation and terminal handling
The wrapper SHALL start Bash with the selected mounts and identity and forward its arguments to Bash, preserving their order, spaces and empty values, in every network mode. `--hull-shell` SHALL be accepted and SHALL behave like an invocation without it. The wrapper SHALL preserve stdin and allocate a TTY only when stdin and stdout are terminals. The session SHALL receive `USER`, `EDITOR=nano` and `VISUAL=nano`, and `TERM`, `COLORTERM`, `LANG` and `LC_ALL` by name when set; unrestricted sessions SHALL also receive `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY` and their lowercase forms by name when set, and restricted sessions never. Offline and unrestricted sessions SHALL forward no credential variable unless `HULL_CORE_ENV_VARS` lists it in unrestricted mode. Restricted invocations SHALL enter through the protected Landlock/seccomp bootstrap before untrusted initialization; arguments, stdin, terminal allocation, signals and exit status SHALL retain the same contract.

#### Scenario: Pipeline invocation
- **WHEN** the wrapper is invoked with redirected stdin and Bash arguments containing spaces or empty values
- **THEN** stdin and arguments reach Bash unchanged without mandatory TTY allocation

#### Scenario: Interactive session
- **WHEN** stdin and stdout are terminals
- **THEN** the wrapper allocates a TTY and forwards an existing `TERM` by name

#### Scenario: Shell invocation
- **WHEN** the same arguments and input are passed with and without `--hull-shell`
- **THEN** Bash receives the same arguments and input and the exit status is the same

#### Scenario: Bootstrap rejects preparation
- **WHEN** restricted-mode bootstrap validation or confinement fails
- **THEN** it exits nonzero without executing Bash or a session-controlled initialization hook
- **AND** the wrapper preserves that failure, reports the enforcement stage on stderr, and removes owned setup resources

#### Scenario: Target WSL enforcement
- **WHEN** the session runs on the measured WSL x86_64 target or a locally qualified native Linux/WSL2 x86_64 installation with usable Landlock ABI >= 3 and standard OCI policy
- **THEN** bootstrap preparation supports that ABI without requiring a kernel upgrade or ABI-9 features
- **AND** both required enforcement layers must install before Bash initialization

#### Scenario: Guarded pipeline and terminal
- **WHEN** a supported restricted session receives piped input or an interactive terminal
- **THEN** the bootstrap preserves empty/spaced arguments and input/terminal behavior
- **AND** bootstrap diagnostics do not contaminate Bash stdout

#### Scenario: Locale and proxy forwarding
- **WHEN** the host sets `LANG`, `HTTPS_PROXY` and `EDITOR=vim`
- **THEN** an unrestricted session receives `LANG` and `HTTPS_PROXY` by name and `EDITOR=nano`
- **AND** an offline session receives `LANG` but not `HTTPS_PROXY`

### Requirement: Side effect free wrapper help
`--hull-help` SHALL display wrapper options and environment controls successfully without requiring Podman, creating state, or performing engine or image operations.

#### Scenario: Help without prerequisites
- **WHEN** wrapper help is requested with Podman unavailable and invalid runtime configuration
- **THEN** help succeeds without creating directories or contacting an engine

### Requirement: Predictable image operations
The wrapper SHALL build an absent image and refresh it on `--hull-build` only with explicit `HULL_CORE_MAINTENANCE=1`, using the Containerfile beside the resolved wrapper script. Without that exact authorization, a required build SHALL fail with maintenance guidance before image acquisition or build. Runtime network mode SHALL NOT grant maintenance authority or imply filtering of host image pulls or build RUN steps. An image-inspection error other than absence SHALL fail without starting a build or container. Build failures SHALL stop launch and preserve the failure status. A build SHALL first pull any missing exact `FROM` base, then run `podman build --pull=never --format docker` without a timeout and with stdin from `/dev/null`, passing a trusted host CA bundle only as the `build-ca` build secret. Every image SHALL carry a `build-inputs-hash` label over its build inputs; a launch SHALL refuse an image whose label does not match the current inputs, with rebuild guidance. `--hull-build` with no application argument SHALL validate every launch setting, build, and exit without a session; `--hull-git-worktree` and `--hull-shell` do not count as application arguments. An image name with whitespace or control characters SHALL be refused before any engine operation.

#### Scenario: Image absent from an external workspace
- **WHEN** the wrapper is invoked through a symlink outside its repository with explicit unrestricted mode, the image is absent, and maintenance is explicitly authorized
- **THEN** it builds using the Containerfile beside the physical wrapper script

#### Scenario: Inspection failure
- **WHEN** image inspection reports an engine error rather than absence
- **THEN** the wrapper exits nonzero without attempting a build or launch

#### Scenario: Explicit build fails
- **WHEN** `--hull-build` is requested with explicit maintenance authorization and the build fails
- **THEN** the wrapper returns the build failure status without creating a session container

#### Scenario: Build requires separate authorization
- **WHEN** an image is absent or `--hull-build` is requested without exact maintenance authorization
- **THEN** the wrapper exits before any pull or build with guidance for an operator maintenance invocation
- **AND** unrestricted runtime mode does not implicitly authorize that build

#### Scenario: Restricted setup gates build
- **WHEN** an offline invocation, including the default mode, lacks a protected installation or carries a leftover exact `HULL_CORE_PODMAN=1`
- **THEN** startup fails before image build even with maintenance authorization

#### Scenario: Build-only operation
- **WHEN** `--hull-build` is given with maintenance authorization and no application argument, also together with `--hull-git-worktree`
- **THEN** the wrapper validates its settings, builds the image and exits with the build status without creating a container
- **AND** an invalid setting, such as a leftover delegation opt-in, stops it before the build

#### Scenario: Stale image
- **WHEN** the Containerfile or another build input changed after the image was built
- **THEN** a launch without `--hull-build` stops before creation and names the rebuild command

### Requirement: Minimal image build context
Automatic and explicit image builds SHALL exclude repository metadata, local credentials and state, caches, and unrelated project files from the build context. The build recipe and explicitly required build inputs SHALL remain available. This filtering SHALL apply when the wrapper is invoked through a symlink or outside its repository.

#### Scenario: Sensitive and unrelated files are excluded
- **GIVEN** a synthetic build context contains Git metadata, shell configuration state, isolated state, environment files, caches, and an unrelated nested file
- **WHEN** the repository's build-context filtering is applied
- **THEN** those files are unavailable to build instructions consuming the context
- **AND** the Containerfile remains available

#### Scenario: Both wrapper build paths use the filter
- **WHEN** an absent image triggers an automatic build or `--hull-build` requests a refresh from another working directory
- **THEN** both builds use the filtered context beside the resolved wrapper script
- **AND** build failures retain their existing status and prevent launch

### Requirement: First-user setup and migration guidance
`README.md`, wrapper help, and linked platform guides (`docs/linux.md`, `docs/macos.md`, `docs/windows.md`) SHALL identify `--hull-setup` (or `--hull-install` on Windows) as the first step, explain adding `~/.local/bin` to `PATH` and using the managed command, state that `offline` is the default mode without `provider` in the reference, and document explicit `unrestricted` direct checkout invocations.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads wrapper help or `README.md`
- **THEN** concise Quick Start instructions show how to prepare `PATH`, run setup, and start sessions with the managed command
- **AND** explain that an offline session has no external network and no unrestricted fallback is automatic

#### Scenario: Operator migrates an existing direct invocation
- **WHEN** an operator reads the direct-invocation guidance in `docs/linux.md` (linked from `README.md`)
- **THEN** it gives explicit `unrestricted` examples, including separately authorized maintenance, and states that a direct offline invocation needs a protected installation
- **AND** it does not imply that mode selection proves restricted readiness

### Requirement: Optional session lifetime limit
`HULL_CORE_RUN_TIMEOUT` SHALL set the native engine lifetime of the shell container in whole seconds. When it is unset, empty or `0`, no lifetime limit SHALL apply. Any other value that is not a positive decimal integer SHALL fail with status 1 before engine queries. The limit SHALL be independent of the 20-second shutdown budget.

#### Scenario: Lifetime disabled by default
- **WHEN** `HULL_CORE_RUN_TIMEOUT` is unset
- **THEN** the shell container is created without a lifetime limit

#### Scenario: Lifetime expires
- **WHEN** `HULL_CORE_RUN_TIMEOUT=60` is set and Bash is still running after 60 seconds
- **THEN** the engine stops the shell container
- **AND** the wrapper prints a stderr notice that the session lifetime limit was reached
- **AND** the wrapper exits with the engine client's status (255 on the measured Podman 4.9.3 server), then cleans up owned resources within the shutdown budget

#### Scenario: Session ends before the limit
- **WHEN** Bash exits before the limit
- **THEN** the wrapper propagates its exit status unchanged and prints no lifetime notice

#### Scenario: Invalid lifetime value
- **WHEN** `HULL_CORE_RUN_TIMEOUT` is negative, fractional or non-numeric
- **THEN** the wrapper exits with status 1 and names the variable before any engine query or state creation

### Requirement: Qualification binds agent hardening settings
The qualification identity of a restricted installation SHALL include:
- the agent capability and no-new-privileges settings.
- the selected memory, CPU and process budgets.
- the set of agent and proxy budgets actually enforced, as determined by the controllers the engine delegates.
- the mechanism enforcing each agent and proxy process budget: cgroup controller, process rlimit, or none.
- the session lifetime setting.

Different effective settings SHALL require new qualification evidence before application execution.

#### Scenario: Budget changed after qualification
- **WHEN** a restricted installation was qualified with default budgets and the operator launches with `HULL_CORE_PIDS_LIMIT=1024`
- **THEN** the managed bootstrap qualifies the effective 1024-process budget before the shell starts

#### Scenario: Qualification with matching settings
- **WHEN** the operator qualifies and launches with the same budgets and lifetime
- **THEN** the qualification check accepts the report

#### Scenario: Controller delegation changed after qualification
- **WHEN** an installation was qualified while `cpu` was not delegated and the engine later delegates `cpu`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

#### Scenario: Process budget mechanism changed after qualification
- **WHEN** an installation was qualified with the agent process budget on the process rlimit fallback and the engine later delegates `pids`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

### Requirement: Hardening controls are documented
Wrapper help and `docs/security.md` (linked from `README.md`) SHALL document:
- the budget variables, their defaults and accepted formats;
- the process rlimit fallback, its per-session scope, the condition under which it applies, and that memory and CPU have no fallback;
- the lifetime variable;
- the unsafe-workspace override and the refused directories;
- that capabilities are dropped in every mode.

Help SHALL remain side effect free.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--hull-help`
- **THEN** the output lists `HULL_CORE_MEMORY_LIMIT`, `HULL_CORE_CPU_LIMIT`, `HULL_CORE_PIDS_LIMIT`, `HULL_CORE_RUN_TIMEOUT` and `HULL_CORE_ALLOW_UNSAFE_WORKSPACE` with their defaults
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads about the process rlimit fallback
- **WHEN** the operator reads `docs/security.md` or wrapper help
- **THEN** it states that, without the `pids` controller, the process budget is enforced through the process rlimit per session when the host counts it per container
- **AND** it states that the usable process count is slightly below the budget because of container startup tasks

### Requirement: Offline is the default runtime mode
An ordinary launch with an unset or empty `HULL_CORE_NETWORK` SHALL run in `offline` mode. `mirror` and `unrestricted` SHALL apply only when selected explicitly or supplied by validated managed preferences. `provider` and any other value SHALL fail with status 1 before engine queries, state creation or image operations, naming the accepted values `offline`, `mirror` and `unrestricted`.

#### Scenario: No mode selected
- **WHEN** the wrapper is invoked from a protected installation without `HULL_CORE_NETWORK`
- **THEN** the session starts in offline mode and stderr reports `network mode=offline`

#### Scenario: Explicit unrestricted mode
- **WHEN** `HULL_CORE_NETWORK=unrestricted` is set
- **THEN** the session starts with ordinary runtime networking and no guard or proxy

#### Scenario: Provider mode requested
- **WHEN** `HULL_CORE_NETWORK=provider` is set
- **THEN** the wrapper exits with status 1, states that the reference profile declares no authentication method, and performs no engine or image operation

#### Scenario: Explicit mirror mode
- **WHEN** `HULL_CORE_NETWORK=mirror` is selected for a qualified installation
- **THEN** the session reports `network mode=mirror` and reaches approved dependency profiles through the confined mirror
- **AND** the launch uses the restricted guard and no provider policy or authentication method

### Requirement: Missing offline installation directs to setup
When an ordinary offline launch, including the default mode, runs from a location without a protected installation, the wrapper SHALL exit with status 1 and an English stderr message naming `--hull-setup` and the explicit `unrestricted` alternative. This refusal SHALL precede engine queries, state creation and image/resource operations, and SHALL NOT prompt or run setup.

#### Scenario: First invocation from a checkout
- **WHEN** the wrapper is invoked from its repository checkout without a network mode, interactively or with redirected input
- **THEN** it returns status 1 with the setup-required stderr message and no stdout
- **AND** it creates no state or runtime resources and performs no engine or image operation

#### Scenario: Build and shell options cannot bypass setup
- **WHEN** such an invocation uses shell, build or worktree options, including combinations with `HULL_CORE_MAINTENANCE=1`
- **THEN** it receives the same setup-required refusal before state creation or engine operations
- **AND** maintenance consent does not select a runtime mode

#### Scenario: Dedicated entry points remain reachable
- **WHEN** help, interactive setup or the standalone qualification operation is requested without a network mode
- **THEN** that entry point retains its own argument, terminal, prerequisite and enforcement checks
- **AND** help still takes precedence and qualification still cannot execute a supplied command

### Requirement: Extra variables forwarded by name
`HULL_CORE_ENV_VARS` SHALL list host variable names, separated by whitespace, to forward into the session by name, never by value. An invalid name SHALL stop the launch before any engine or state operation. Unset or empty variables SHALL NOT be forwarded. Reserved names SHALL be skipped with one notice each.

#### Scenario: Listed variable reaches the session
- **WHEN** `HULL_CORE_ENV_VARS="GH_TOKEN"` is set and `GH_TOKEN` has a value
- **THEN** the session receives `GH_TOKEN` by name and the value is absent from engine arguments

#### Scenario: Names reserved by mode
- **WHEN** the list names a variable the launcher or agent part sets, a proxy, CA or restricted setting in a restricted mode, or in provider mode another method's credential variable
- **THEN** that name is skipped with a notice

#### Scenario: Reserved or invalid name
- **WHEN** the list names `HOME`, or names `HTTPS_PROXY` in offline mode
- **THEN** that name is skipped with a notice and the session starts
- **AND** a name such as `1BAD` stops the launch before any engine query

### Requirement: Leftover delegation opt-in is refused
An exact `HULL_CORE_PODMAN=1` in the launch environment SHALL stop every session launch and build-only operation, in every network mode, before any engine query or image operation. The diagnostic SHALL state that host Podman delegation was removed. It SHALL direct the operator to add needed images as toolchains and to unset the variable. Other values of the variable, and the former socket override, SHALL be ignored.

#### Scenario: Unrestricted launch with the old opt-in
- **WHEN** an operator starts an unrestricted session with `HULL_CORE_PODMAN=1`
- **THEN** the wrapper exits nonzero before querying an engine, names the variable, and points to image toolchains and `docs/toolchains.md`

#### Scenario: Other values
- **WHEN** `HULL_CORE_PODMAN` is empty or `0`, or `HULL_CORE_PODMAN_SOCKET` is set
- **THEN** the launch proceeds as if the variables were unset, and no Podman socket is mounted

#### Scenario: Help and toolchain commands
- **WHEN** `--hull-help` or `--hull-toolchain list` runs with `HULL_CORE_PODMAN=1`
- **THEN** the command succeeds unchanged

## ADDED Requirements

### Requirement: Old option names have no special meaning

The launcher SHALL treat only `--hull-` options as its own. An argument that starts with `--container-` SHALL reach the session command unchanged, like any other argument, and SHALL NOT start setup, help, build or another launcher action.

#### Scenario: Old setup option

- **WHEN** an operator runs `hull-core --container-setup`
- **THEN** no setup runs, and the session's shell receives `--container-setup` as its argument
