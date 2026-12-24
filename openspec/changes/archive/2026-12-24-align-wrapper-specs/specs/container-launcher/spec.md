## ADDED Requirements

### Requirement: Image name override
`<P>_IMAGE` SHALL select the image used for inspection, build and session creation. When it is unset or empty, the wrapper SHALL use the profile's agent image at `:latest`. A value containing whitespace or control characters SHALL stop with status 1 before engine queries.

#### Scenario: Default image
- **WHEN** `<P>_IMAGE` is unset
- **THEN** the wrapper inspects, builds when missing under maintenance authorization, and runs the profile's agent image at `:latest`

#### Scenario: Custom image name
- **WHEN** `<P>_IMAGE` names a valid custom image and maintenance is authorized
- **THEN** the wrapper inspects, builds and runs exactly that name

### Requirement: Shutdown prerequisite and user guidance
The wrapper SHALL check for GNU coreutils `timeout` before session creation and fail with an actionable prerequisite diagnostic when it is unavailable. Wrapper help and documentation SHALL describe the bounded shutdown deadlines, signal statuses, owned-only cleanup and manual recovery when the engine is unavailable. Help SHALL remain available without Podman, timeout or state creation.

#### Scenario: Timeout unavailable
- **WHEN** a session would start but coreutils `timeout` is unavailable
- **THEN** the wrapper fails before container creation with an actionable prerequisite diagnostic

#### Scenario: Help without lifecycle tools
- **WHEN** wrapper help is requested without Podman or timeout
- **THEN** help succeeds without state or engine side effects and describes shutdown behavior

### Requirement: Approval bypass preference validation
A profile's approval-bypass variable SHALL accept `0`, `1`, `true`, `false`, `yes`, `no` and empty, case-insensitively; other values SHALL fail first. Enabled SHALL affect only application approvals, never shell mode or qualification probes, and change no mounts, forwarding, delegation or hardening. Help documents it.

#### Scenario: Invalid value
- **WHEN** it has another value
- **THEN** launch fails before engine or state operations

### Requirement: Launch verification boundaries are documented
Wrapper help SHALL explain the absolute Unix `CONTAINER_HOST` path beyond `/`, one-record launch verification with no terminator or one final LF, and that extra records stop startup; `docs/linux.md` SHALL state the endpoint rule.

#### Scenario: Launch guidance
- **WHEN** help or `docs/linux.md` is read
- **THEN** the endpoint and response boundaries are stated

### Requirement: Workspace-index container names
The wrapper SHALL derive the name prefix from the physical launch directory with sanitization and fallback, list running and stopped containers, and start above the highest one-to-nine-digit decimal suffix; other suffixes SHALL be ignored, and a listing failure SHALL stop startup.

#### Scenario: Existing suffixes
- **WHEN** names include `project-08` and `project-2`
- **THEN** the first candidate is `project-9` and invalid suffixes are ignored

### Requirement: Owned container identity evidence
The wrapper SHALL track its container in a private creation record with one full 64-character hexadecimal ID and at most one final LF; malformed, empty or extra records SHALL NOT authorize removal. Removal SHALL target only a verified owned ID, never a name; create diagnostics SHALL stay separate from the ID.

#### Scenario: Failed create
- **WHEN** create fails after a valid record
- **THEN** only that ID is removed, preserving status

### Requirement: Interrupted creation reconciliation
A handled signal during creation SHALL cancel the client within the shutdown budget and recover a container from the validated record, create output, then ownership label. It SHALL remove only that verified container, never start or retry the application, report unresolved creation, and claim no engine cancellation.

#### Scenario: Stalled create
- **WHEN** a signal arrives during creation
- **THEN** it exits with that status after cleanup

### Requirement: Session containers carry one ownership label
Each session container SHALL carry `io.hull-core.session=<private session token>` and no other `io.hull-core.*` label. The wrapper SHALL treat a container as its own only when it carries that label with the session's token, so a container without it, such as one labeled under a pre-rename prefix, is never removed or adopted.

#### Scenario: Container under a pre-rename prefix
- **WHEN** a container named `<prefix>-0` carries only pre-rename labels and a session starts in that workspace
- **THEN** the session reserves `<prefix>-1` and leaves that container untouched

## MODIFIED Requirements

### Requirement: Minimal image build context
Automatic and explicit image builds SHALL exclude repository metadata, local credentials and state, caches, and unrelated project files from the build context. The build recipe and explicitly required build inputs SHALL remain available. This filtering SHALL apply when the wrapper is invoked through a symlink or outside its repository.

#### Scenario: Sensitive and unrelated files are excluded
- **GIVEN** a synthetic build context contains Git metadata, configuration state, isolated state, environment files, caches, and an unrelated nested file
- **WHEN** the repository's build-context filtering is applied
- **THEN** those files are unavailable to build instructions consuming the context
- **AND** the Containerfile remains available

#### Scenario: Both wrapper build paths use the filter
- **WHEN** an absent image triggers an automatic build or `--hull-build` requests a refresh from another working directory
- **THEN** both builds use the filtered context beside the resolved wrapper script
- **AND** build failures retain their existing status and prevent launch

### Requirement: Old option names have no special meaning

The launcher SHALL treat only `--hull-` options as its own. An argument that starts with `--container-` SHALL reach the session command unchanged, like any other argument, and SHALL NOT start setup, help, build or another launcher action.

#### Scenario: Old setup option

- **WHEN** an operator runs `hull-core --container-setup`
- **THEN** no setup runs, and the session receives `--container-setup` as its argument

### Requirement: Optional session lifetime limit
`HULL_CORE_RUN_TIMEOUT` SHALL set the native engine lifetime of the agent container in whole seconds. When it is unset, empty or `0`, no lifetime limit SHALL apply. Any other value that is not a positive decimal integer SHALL fail with status 1 before engine queries. The limit SHALL be independent of the 20-second shutdown budget.

#### Scenario: Lifetime disabled by default
- **WHEN** `HULL_CORE_RUN_TIMEOUT` is unset
- **THEN** the agent container is created without a lifetime limit

#### Scenario: Lifetime expires
- **WHEN** `HULL_CORE_RUN_TIMEOUT=60` is set and the application is still running after 60 seconds
- **THEN** the engine stops the agent container
- **AND** the wrapper prints a stderr notice that the session lifetime limit was reached
- **AND** the wrapper exits with the engine client's status (255 on the measured Podman 4.9.3 server), then cleans up owned resources within the shutdown budget

#### Scenario: Session ends before the limit
- **WHEN** the application exits before the limit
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
- **THEN** the managed bootstrap qualifies the effective 1024-process budget before the session starts

#### Scenario: Qualification with matching settings
- **WHEN** the operator qualifies and launches with the same budgets and lifetime
- **THEN** the qualification check accepts the report

#### Scenario: Controller delegation changed after qualification
- **WHEN** an installation was qualified while `cpu` was not delegated and the engine later delegates `cpu`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

#### Scenario: Process budget mechanism changed after qualification
- **WHEN** an installation was qualified with the agent process budget on the process rlimit fallback and the engine later delegates `pids`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

### Requirement: Transparent invocation and terminal handling
The wrapper SHALL start the session's application with the selected mounts and identity, forward its arguments preserving order, spaces and empty values, and enter the protected bootstrap in restricted modes before untrusted initialization. `--hull-shell` SHALL start Bash with the remaining arguments in every mode. It SHALL preserve stdin and allocate a TTY only when stdin and stdout are terminals. The session SHALL receive `USER`, `EDITOR=nano`, `VISUAL=nano` and the scenarios' variables.

#### Scenario: Pipeline invocation
- **WHEN** the wrapper is invoked with redirected stdin and session arguments containing spaces or empty values
- **THEN** stdin and arguments reach the session application unchanged without mandatory TTY allocation

#### Scenario: Interactive session
- **WHEN** stdin and stdout are terminals
- **THEN** the wrapper allocates a TTY and forwards an existing `TERM` by name

#### Scenario: Shell invocation
- **WHEN** the wrapper is invoked with `--hull-shell`, arguments and input
- **THEN** Bash receives the remaining arguments and input unchanged, and the wrapper returns Bash's exit status

#### Scenario: Bootstrap rejects preparation
- **WHEN** restricted-mode bootstrap validation or confinement fails
- **THEN** it exits nonzero without executing the application or a session-controlled initialization hook
- **AND** the wrapper preserves that failure, reports the enforcement stage on stderr, and removes owned setup resources

#### Scenario: Target WSL enforcement
- **WHEN** the session runs on the measured WSL x86_64 target or a locally qualified native Linux/WSL2 x86_64 installation with usable Landlock ABI >= 3 and standard OCI policy
- **THEN** bootstrap preparation supports that ABI without requiring a kernel upgrade or ABI-9 features
- **AND** both required enforcement layers must install before application initialization

#### Scenario: Guarded pipeline and terminal
- **WHEN** a supported restricted session receives piped input or an interactive terminal
- **THEN** the bootstrap preserves empty/spaced arguments, input/terminal behavior, signals and exit status
- **AND** bootstrap diagnostics do not contaminate session stdout

#### Scenario: Locale and proxy forwarding
- **WHEN** the host sets `LANG`, `HTTPS_PROXY` and `EDITOR=vim`
- **THEN** an unrestricted session receives `LANG` and `HTTPS_PROXY` by name and `EDITOR=nano`
- **AND** an offline session receives `LANG` but not `HTTPS_PROXY`

#### Scenario: Environment forwarded by name
- **WHEN** the host sets `TERM`, `COLORTERM`, `LANG`, `LC_ALL`, and in unrestricted mode the proxy variables, or `HULL_CORE_ENV_VARS` lists a credential variable in unrestricted mode
- **THEN** the session receives those nonempty values by name, restricted modes never forward host proxy or CA variables, and offline and unrestricted sessions forward no credential variable unless `HULL_CORE_ENV_VARS` lists it in unrestricted mode
- **AND** the session receives `USER`, `EDITOR=nano` and `VISUAL=nano`

### Requirement: First-user setup and migration guidance
`README.md`, wrapper help, and linked platform guides (`docs/linux.md`, `docs/macos.md`, `docs/windows.md`) SHALL identify `--hull-setup` (or `--hull-install` on Windows) as the first step, explain adding `~/.local/bin` to `PATH` and using the managed command, state the profile's default mode: offline without authentication methods and provider with them, and document explicit `unrestricted` direct checkout invocations.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads wrapper help or `README.md`
- **THEN** concise Quick Start instructions show how to prepare `PATH`, run setup, and start sessions with the managed command
- **AND** explain that an offline session has no external network and no unrestricted fallback is automatic

#### Scenario: Operator migrates an existing direct invocation
- **WHEN** an operator reads the direct-invocation guidance in `docs/linux.md` (linked from `README.md`)
- **THEN** it gives explicit `unrestricted` examples, including separately authorized maintenance, and states that a direct offline invocation needs a protected installation
- **AND** it does not imply that mode selection proves restricted readiness

### Requirement: Missing offline installation directs to setup
When an ordinary launch in offline mode or in the profile's default mode runs from a location without a protected installation, the wrapper SHALL exit with status 1 and an English stderr message naming `--hull-setup` and the explicit `unrestricted` alternative. This refusal SHALL precede engine queries, state creation and image/resource operations, and SHALL NOT prompt or run setup.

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
