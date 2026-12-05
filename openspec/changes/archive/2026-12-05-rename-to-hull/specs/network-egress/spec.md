# Spec Delta

## MODIFIED Requirements

### Requirement: Client compatibility does not establish enforcement
In provider mode, the shared session helper SHALL set consistent uppercase/lowercase HTTP/HTTPS proxy values and narrowly scoped loopback bypasses, clearing conflicting inherited and image defaults including alternate proxy variables. Unsetting or ignoring them SHALL NOT create a direct route. TLS trust SHALL preserve the existing single-file opt-in host CA contract in every mode.

#### Scenario: Client bypass and incompatible transport
- **WHEN** a command clears proxy variables, uses a wildcard bypass, or requires an unsupported transport
- **THEN** direct egress still fails and no automatic direct fallback or TLS relaxation occurs

#### Scenario: Host CA off and on
- **WHEN** an offline session runs with host CA trust unset and then enabled with `1`
- **THEN** the first run has no host CA mount or wrapper CA variables
- **AND** the second has only the read-only bundle at `/hull-home/ca/bundle.pem` and the four existing CA variables pointing there

### Requirement: Residual exfiltration disclosure
For every profile that declares authentication methods, provider help, setup guidance, the README and the network contract SHALL state that destination and SNI binding cannot distinguish the operator's credentials from attacker-supplied ones, so each allowed host can receive workspace data sent with a foreign key or account. They SHALL name the hosts of each base profile and SHALL NOT present the disclosure or a host reduction as preventing this channel. The launcher core SHALL print the provider help from the profile and the default policy, so every wrapper names the same hosts its policy allows.

#### Scenario: Operator reads the provider limits
- **WHEN** an operator reads the provider help, README or network contract of a wrapper whose profile declares authentication methods
- **THEN** the foreign-credential channel is described for every allowed host of the selected profile
- **AND** the text identifies offline mode as starting without any external channel

#### Scenario: Reference without provider mode
- **WHEN** an operator reads the reference README or network contract
- **THEN** it states that the reference offers no provider mode and that the channel is described by each agent wrapper

#### Scenario: Help follows the policy
- **WHEN** the fixture agent's default policy lists two hosts for a base profile
- **THEN** `--hull-help` names both hosts in the provider disclosure

### Requirement: Private runtime hierarchies admit only verified read-only masks
Before agent code runs, the restricted bootstrap SHALL reject every nested mount below `/tmp`, `/run` and `/var/tmp`, except the engine metadata file `/run/.containerenv`, the provider runtime `/run/hull-egress` and `/run/secrets` when it is a `tmpfs` whose per-mount options are read-only. A writable or non-tmpfs `/run/secrets` SHALL be rejected like any other nested mount.

#### Scenario: Read-only secrets mask
- **WHEN** a restricted session starts with the read-only tmpfs mask at `/run/secrets`
- **THEN** the bootstrap accepts the layout and the agent starts

#### Scenario: Writable secrets mount
- **WHEN** `/run/secrets` is a writable mount, for example the engine default without the mask
- **THEN** startup stops with the nested private IPC mount diagnostic before agent code runs

#### Scenario: Other nested mount
- **WHEN** any other host or tmpfs mount appears below `/tmp`, `/run` or `/var/tmp`, read-only or not
- **THEN** startup stops before agent code runs

### Requirement: Runtime modes with an offline default
The reference wrapper SHALL accept `HULL_CORE_NETWORK=offline|mirror|unrestricted` and apply `offline` when it is unset or empty. `mirror` SHALL require explicit selection or a validated saved operator choice. `provider` SHALL be accepted only for a profile that declares authentication methods. Other values SHALL fail before image operations. Only explicit `unrestricted` SHALL remove the destination boundary; session-writable configuration SHALL NOT select or broaden it.

#### Scenario: Default and invalid selection
- **WHEN** an ordinary invocation leaves the effective mode unset or empty
- **THEN** it starts an offline session, subject to every offline prerequisite
- **AND** `provider` or an unknown nonempty mode fails with an invalid-mode diagnostic without image operations or session startup

#### Scenario: Policy cannot escalate itself
- **WHEN** workspace settings, application state, or commands request a broader policy or remove proxy variables
- **THEN** the running session retains its operator-selected outer boundary

#### Scenario: Offline operation
- **WHEN** offline mode applies by default, by explicit operator choice or from a validated managed launcher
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
