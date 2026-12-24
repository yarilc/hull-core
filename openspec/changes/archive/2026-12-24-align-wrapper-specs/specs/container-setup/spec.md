## MODIFIED Requirements

### Requirement: Credential-preserving authentication assistance
For profiles with authentication methods in modes using provider authentication, setup SHALL support reusing selected shared account state or offering an explicit fresh login in isolated state; a profile without methods SHALL skip authentication entirely. It SHALL NOT copy credentials, collect or persist API keys/tokens in setup preferences, or require an API key for account use. Authentication SHALL use the chosen installed sandbox and preserve its selected network and CA policies.

#### Scenario: Fresh account login
- **WHEN** an account user chooses fresh isolated state and accepts login after sandbox validation
- **THEN** setup invokes the profile's login command through the configured sandbox and lets the application persist credentials in that state
- **AND** setup records no token, authorization code or credential-bearing login URL

#### Scenario: API key unavailable
- **WHEN** API mode is selected but no API key is available
- **THEN** sandbox preparation can complete with authentication explicitly pending and instructions for supplying the key through the existing runtime mechanism
- **AND** no paid model request is made automatically

#### Scenario: Profile without authentication methods has nothing to authenticate
- **WHEN** setup completes with a profile that declares no authentication methods
- **THEN** it offers no login, asks for no key and reports authentication as not applicable

#### Scenario: Mirror mode skips authentication assistance
- **WHEN** setup runs in mirror mode with a profile that declares authentication methods
- **THEN** it offers no login and asks for no key

### Requirement: Mode-specific image and guard preparation
Setup SHALL prepare the runtime image via the wrapper's build-only command, the digest-pinned session engine image, and the engine seccomp profile. Restricted modes SHALL add a static guard and digest manifest; provider mode (when authentication methods exist) SHALL add a policy, runtime directory, and immutable proxy image. Mirror and provider setup SHALL prepare the egress service with protected mirror modules, trust, and qualification inputs, reusing suitable artifacts unless refreshed.

#### Scenario: Fresh provider setup
- **WHEN** provider setup is approved with no prepared artifacts for a profile with authentication methods
- **THEN** setup prepares the pinned build inputs, toolchain, runtime and proxy images, compiles the guard and validates its manifest and policy
- **AND** launch preferences refer to an inspected immutable proxy image rather than an unresolved local tag

#### Scenario: Offline or unrestricted setup
- **WHEN** setup prepares offline mode as the default for a profile without authentication methods
- **THEN** it prepares the runtime, the guard and the engine image without requiring a provider proxy image or authentication
- **AND** unrestricted setup requires neither the restricted guard nor provider proxy components

#### Scenario: Preparation fails
- **WHEN** an image build, image inspection, guard compilation or validation fails
- **THEN** setup reports the failed stage and leaves the last working installation selected
- **AND** it does not substitute a different policy, toolchain or network mode

#### Scenario: Engine image and profile recorded
- **WHEN** setup prepares any mode
- **THEN** the installation records the engine image identity and the engine seccomp profile, and a later setup reuses them unless their inputs or the engine host's default profile changed

#### Scenario: Fresh mirror setup
- **WHEN** mirror setup is approved on an installation with no prepared assets
- **THEN** setup prepares the guard and trusted mirror service and qualifies them through the selected runtime path
- **AND** setup prepares the private profile library and reports authentication as not applicable

### Requirement: Saved budgets govern managed launches and verification
The managed launcher SHALL supply the saved budgets and lifetime through `HULL_CORE_MEMORY_LIMIT`, `HULL_CORE_CPU_LIMIT`, `HULL_CORE_PIDS_LIMIT` and `HULL_CORE_RUN_TIMEOUT` when these are absent from the launch environment. An explicitly present variable SHALL take precedence. Setup smoke and qualification SHALL use the saved values for every budget the engine can enforce, through its cgroup controller or the process rlimit fallback.

#### Scenario: Managed launch uses saved budgets
- **WHEN** the user launches through the managed command with no budget variables exported
- **THEN** the agent container receives the saved budgets and lifetime
- **AND** a restricted launch reuses the setup report when it matches the current identity and is reusable, or qualifies the same settings for the current host

#### Scenario: Explicit override differs from qualified values
- **WHEN** the user exports `HULL_CORE_MEMORY_LIMIT=16g` for a restricted managed launch qualified with `4g`
- **THEN** the managed bootstrap qualifies the effective 16g limit and starts the application only after qualification succeeds

#### Scenario: Smoke verifies saved values
- **WHEN** setup runs its installed smoke check
- **THEN** the smoke compares the effective cgroup limits of every cgroup-enforced budget with the saved budgets, not with ambient environment values
- **AND** when the process budget uses the rlimit fallback, it compares the effective soft and hard process rlimit with the saved process budget
- **AND** it requires every budget whose controller is missing to have no cgroup limit

#### Scenario: Setup plan names unenforced budgets
- **WHEN** setup runs on an engine that does not delegate the `cpu` controller
- **THEN** the setup plan lists the CPU budget as not enforced, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names the process rlimit fallback
- **WHEN** setup runs on an engine that does not delegate the `pids` controller, on a host that counts the process rlimit per container
- **THEN** the setup plan lists the process budget as enforced through the process rlimit, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names a cgroup manager without limits
- **WHEN** setup runs on a rootless engine with the `cgroupfs` cgroup manager that reports every controller
- **THEN** the setup plan lists no enforced cgroup budget, names the `cgroupfs` manager as the reason for the memory and CPU budgets, and lists the process budget mechanism
- **AND** setup continues without an extra question

### Requirement: Verified readiness with separate authentication status
Setup SHALL declare the selected sandbox ready only after installed-path checks, engine verification, artifact validation and a smoke launch succeed through the actual selected runtime path. Restricted candidates SHALL additionally pass the installation enforcement gate and publish its protected matching report before activation. Completion output SHALL separately report authentication as verified, pending or not applicable, provide the launch/rerun commands and identify PATH requirements.

#### Scenario: Sandbox smoke check succeeds
- **WHEN** the selected installation passes its smoke check
- **THEN** setup reports sandbox readiness and the resolved managed launch command
- **AND** a version or launch smoke check alone does not imply authenticated provider success
- **AND** with a profile that declares no authentication methods the authentication status is not applicable in every mode

#### Scenario: Login or optional authentication check skipped
- **WHEN** the sandbox is usable but authentication was skipped, unavailable or failed
- **THEN** setup reports sandbox ready and authentication pending with the appropriate next command
- **AND** it does not claim a working authenticated model request

#### Scenario: Enforcement check fails
- **WHEN** the restricted gate cannot install required enforcement, fails a required control or cannot publish a protected matching report
- **THEN** setup reports incomplete setup, returns nonzero and does not activate the candidate installation

#### Scenario: Setup repeats qualification after relevant updates
- **WHEN** setup prepares changed kernel, engine/backend, security-policy state, protected enforcement code, container hardening or effective image/policy identities
- **THEN** it reruns qualification for the candidate and preserves the previous activation until successful report publication
- **AND** interruption or failed revalidation never replaces the previous report with an apparent pass

#### Scenario: Local qualification and measured acceptance differ
- **WHEN** a candidate passes locally on a combination without recorded full release acceptance
- **THEN** setup identifies it as locally qualified and not release-measured
- **AND** active SELinux/AppArmor is reported without guaranteeing compatibility or claiming authentication success

### Requirement: Per-wrapper setup image identity
Setup SHALL label every session engine, egress proxy, and guard toolchain image it builds with `io.hull.product=<profile.name>` so that different wrappers on the same Podman engine produce distinct immutable image IDs while sharing underlying filesystem layers. Before reusing an existing engine, proxy, or guard toolchain image, setup SHALL verify that the image carries `io.hull.product=<profile.name>`, and SHALL build a wrapper-labeled image when the label is missing or names another product.

#### Scenario: Two wrappers on the same engine get distinct image IDs
- **WHEN** two different wrappers run setup on the same Podman engine with identical shared build inputs
- **THEN** each wrapper builds its engine, egress proxy, and guard toolchain images with `--label io.hull.product=<wrapper>`
- **AND** the resulting image IDs differ between the two wrappers so `podman ps` lists each session's engine and egress containers under its own wrapper's tags

#### Scenario: Reuse migrates off a pre-existing unlabeled shared image
- **WHEN** an existing installation recorded an engine, proxy, or guard toolchain image ID built before per-wrapper product labels existed and the operator reruns `--hull-advanced-setup` declining refresh
- **THEN** setup detects that the recorded image lacks `io.hull.product=<profile.name>` and rebuilds it with that label rather than reusing the unlabeled shared image

#### Scenario: Reuse accepts a matching labeled image
- **WHEN** an installation reruns `--hull-advanced-setup` declining refresh with unchanged inputs and the previously recorded engine, proxy, or guard toolchain image carries `io.hull.product=<profile.name>`
- **THEN** setup reuses that image ID and tags it for the new candidate release

#### Scenario: Engine capability label is preserved
- **WHEN** setup builds the session container engine image with `io.hull.product=<profile.name>`
- **THEN** the engine image retains its `io.containers.capabilities` label unchanged

### Requirement: State mode explanation names the shared directories
Before advanced setup asks for the state mode, it SHALL explain that shared state exposes the selected host configuration and each directory in the profile's `native.shared_dirs`, named in profile order. When the profile declares no shared directory, the explanation SHALL say that no other directory is shared. It SHALL also explain that isolated state starts a fresh private home and copies nothing.

#### Scenario: Profile with shared directories
- **WHEN** advanced setup reaches the state question for a profile that declares two shared directories in `native.shared_dirs`
- **THEN** the explanation names both directories in profile order

#### Scenario: Profile without shared directories
- **WHEN** advanced setup reaches the state question for a profile whose `native.shared_dirs` is empty
- **THEN** the explanation says that shared state exposes no other directory
- **AND** it names no directory
