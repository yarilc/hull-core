## RENAMED Requirements

- FROM: `### Requirement: Runtime modes with an offline default`
- TO: `### Requirement: Runtime modes with a profile default`

## ADDED Requirements

### Requirement: Other provider upstreams need named profiles
Provider mode SHALL admit only the selected profile's hosts. Other upstreams, endpoints and gateways SHALL need separately named, approved profiles; a base profile SHALL NOT be extended in place, and writable settings, keys and extensions SHALL NOT add hosts. Browser callbacks SHALL open no port or host-network exception.

#### Scenario: Other upstream
- **WHEN** settings name another host
- **THEN** it is denied, adding no host

## MODIFIED Requirements

### Requirement: Agent-neutral shared sandbox components
The shared network sandbox, setup and launcher components, the shared tests and the compiled guard SHALL contain no agent-specific identifiers. That covers the identifiers the checkout's own profile declares and those of every sibling wrapper checkout found next to it. In-container paths, the guard binary name and the multiplex protocol marker SHALL be agent-neutral. Host-visible images, labels, variables and installation paths SHALL stay per-agent, as declared by the profile.

#### Scenario: Shared components contain an agent identifier
- **WHEN** a shared file contains an agent-specific identifier declared by the profile, outside the documented allow-list
- **THEN** the alignment test fails

#### Scenario: Shared components contain a sibling wrapper's identifier
- **WHEN** the checkout has sibling wrapper checkouts next to it, and a shared file contains an identifier one of their profiles declares
- **THEN** the alignment test fails naming the file and line
- **AND** without sibling checkouts the test is skipped with a reason, and the own-profile check still runs

#### Scenario: Two wrappers on the same host
- **WHEN** two wrappers using different profiles run restricted sessions or qualification concurrently
- **THEN** each creates, inspects and cleans up only resources carrying its own profile's labels and image names

#### Scenario: Unchanged operator interface
- **WHEN** an existing user runs the wrapper with the same environment variables, images and saved setup preferences after requalification
- **THEN** modes, profiles, hosts, defaults, hardening and diagnostics behave as before the change

### Requirement: Destination-binding acceptance evidence
The reference SHALL keep controlled positive/negative destination-binding evidence through the production guard, relay and proxy on the supported WSL ABI-3 target, driven through the shared session helper with the fixture profile. Parser tests and historical transport passes SHALL remain separate from production acceptance. Real authenticated checks belong to the agent wrappers and SHALL require separate authorization; unavailable checks SHALL be labeled unavailable.

#### Scenario: Controlled shared-address regression
- **WHEN** acceptance exercises two controlled TLS hostnames at one address with certificates valid for the respective names
- **THEN** matching CONNECT/SNI succeeds with certificate verification and the authorized-CONNECT/different-SNI case fails before client bytes reach the upstream
- **AND** a controlled unfiltered positive control demonstrates that the alternate hostname is otherwise reachable at that address

#### Scenario: Regression and compatibility matrix
- **WHEN** a change to the proxy, relay, guard or session helper is assessed before tagging
- **THEN** evidence covers malformed/missing/duplicate/conflicting SNI, non-TLS, ECH, fragmentation, inspection limits/deadlines, concurrency, direct multiplex use, channel/proxy failure, and old-proxy rejection
- **AND** controlled TLS/streaming tests cover the narrow and wide fixture profiles, bad-certificate rejection, CA off/on, and long-lived/WebSocket transport, without real credentials

#### Scenario: Historical observation provenance
- **WHEN** the validation record mentions earlier wrapper-specific observations, such as the 2026-11-07 CONNECT followed by Cloudflare SNI and HTTP 403
- **THEN** they stay recorded as history of the imported repository and are not presented as evidence of the reference wrapper

### Requirement: Mandatory inherited IPC enforcement
Restricted sessions SHALL admit qualifying native Linux and WSL2 x86_64 installations and Linux aarch64 guests on Apple Silicon Podman Machine, with usable Landlock ABI >= 3, using filesystem confinement plus an additional restrictive in-process seccomp filter before session code. Restrictions SHALL survive descendants. The standard OCI seccomp profile and any active SELinux/AppArmor policy SHALL remain active. Compatibility with SELinux/AppArmor SHALL NOT be guaranteed; their enabled status alone SHALL NOT reject preparation. No ABI-9 feature or kernel upgrade SHALL be required.

#### Scenario: Target WSL kernel
- **WHEN** the measured WSL x86_64 target provides usable ABI 3 and permits both required enforcement layers
- **THEN** restricted preparation does not reject it solely for lacking newer Landlock IPC rights
- **AND** local qualification requires the installation enforcement gate, while measured release support requires separately recorded real-rootless acceptance

#### Scenario: Unsupported or blocked kernel features
- **WHEN** ABI is below 3, required Landlock rules or the additional filter cannot install, or the syscall architecture is unsupported
- **THEN** startup fails before the application, a session command, the relay or application initialization
- **AND** no privilege addition, replacement/weakened OCI profile, automatic kernel change or unrestricted retry occurs

#### Scenario: Native approvals cannot remove confinement
- **WHEN** a session forks, execs, creates threads or starts a nested Bubblewrap sandbox
- **THEN** all session-controlled descendants retain both enforcement layers and cannot acquire unfiltered external peers
- **AND** another session sharing file state does not gain access to its IPC

#### Scenario: Native Linux with active security modules
- **WHEN** native Linux x86_64 reports SELinux or AppArmor enabled
- **THEN** preparation evaluates actual enforcement and local qualification without rejecting the enabled status alone
- **AND** any policy denial stops preparation without disabling security modules, changing labels or adding privileges

#### Scenario: Native Apple Silicon guest
- **WHEN** a Linux aarch64 guest on Apple Silicon provides usable Landlock ABI 3 or later and permits both enforcement layers
- **THEN** the guard applies both enforcement layers before starting session code
- **AND** descendants retain confinement and the existing OCI and Linux security policies remain active

### Requirement: Provider access for remote inference
For profiles with authentication methods the launcher help and README SHALL explain provider access for remote inference, list the approved hosts of each base profile and identify offline and mirror modes as lacking hosted model access. The network contract SHALL explain the scope of destination filtering within end-to-end TLS.

#### Scenario: Operator reads the provider limits
- **WHEN** an operator reads the network contract
- **THEN** it explains that the selected service receives prompts and selected context and that destination filtering does not enforce the account or request contents

#### Scenario: Help follows the policy
- **WHEN** the default policy lists multiple hosts for a profile
- **THEN** help lists each of those hosts under that profile

#### Scenario: Profile without authentication methods
- **WHEN** the documentation describes supported modes for a profile without authentication methods
- **THEN** it identifies provider access as a feature of wrappers with authentication methods and states that the profile has no provider access

### Requirement: Runtime modes with a profile default
The wrapper SHALL accept `HULL_CORE_NETWORK=offline|mirror|provider|unrestricted`, with `provider` accepted only for a profile that declares authentication methods. An unset or empty mode SHALL select `provider` with authentication methods and `offline` otherwise. `mirror` SHALL require explicit selection or a validated saved choice. Other values SHALL fail before image operations. Only explicit `unrestricted` SHALL remove the boundary; session-writable configuration SHALL NOT broaden it.

#### Scenario: Default and invalid selection
- **WHEN** an ordinary invocation leaves the effective mode unset or empty
- **THEN** a profile without authentication methods starts an offline session subject to every offline prerequisite
- **AND** a profile with authentication methods selects provider mode subject to its provider prerequisites, while provider for a profile without authentication methods or an unknown nonempty mode fails with an invalid-mode diagnostic without image operations or session startup

#### Scenario: Policy cannot escalate itself
- **WHEN** workspace settings, application state, or commands request a broader policy or remove proxy variables
- **THEN** the running session retains its operator-selected outer boundary

#### Scenario: Offline operation
- **WHEN** offline mode applies as the profile default, by explicit operator choice or from a validated managed launcher
- **THEN** the wrapper applies all existing restricted platform, protected-installation, guard and qualification requirements
- **AND** the resulting session cannot reach external services

#### Scenario: Explicit unrestricted operation
- **WHEN** an operator explicitly chooses unrestricted mode, or the validated managed launcher supplies that saved choice
- **THEN** the mode retains its existing authority, prerequisite and separate maintenance requirements
- **AND** failed restricted preparation never falls back to unrestricted networking

#### Scenario: Qualification is not an ordinary session
- **WHEN** the standalone fixed qualification operation is invoked with no effective network mode
- **THEN** its existing offline qualification default and protected-fixture checks remain available
- **AND** neither that operation nor its internal probe admits an arbitrary application command or bypasses enforcement

#### Scenario: Toolchains or workspace request mirror profiles in offline mode
- **WHEN** the effective mode is offline and a workspace or toolchain names mirror profiles
- **THEN** the session starts without the mirror, relay egress descriptor or external access

### Requirement: Profiles without authentication methods
The profile loader SHALL accept a profile with no authentication method and without an approval-bypass variable. Its policy file SHALL then declare no policy profiles. For such a profile, the shared session helper, setup and qualification SHALL refuse provider mode before any image, proxy or container operation, naming the absence of authentication methods.

#### Scenario: Profile without authentication methods loads
- **WHEN** a profile declares `"auth": {}` and no `approval_bypass_env`, with a policy whose `profiles` is empty
- **THEN** the profile and policy load and offline, mirror and unrestricted sessions can start

#### Scenario: Provider requested without methods
- **WHEN** provider mode reaches the session helper, setup or qualification with such a profile
- **THEN** the operation fails before image, proxy or container operations and the diagnostic states that the profile declares no authentication method

#### Scenario: Empty policy with declared methods
- **WHEN** a profile declares authentication methods and its policy file declares no profiles
- **THEN** policy validation fails as before
