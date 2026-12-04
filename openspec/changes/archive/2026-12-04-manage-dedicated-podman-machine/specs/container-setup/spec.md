# Spec Delta

## MODIFIED Requirements

### Requirement: Installed host prerequisites only
Setup SHALL check that Podman is installed and the chosen engine supports Linux rootless operation. It SHALL diagnose missing user-session, rootless, native-storage and selected-mode dependencies with actionable guidance. It SHALL NOT install host packages, invoke privilege escalation, edit subordinate ID ranges, enable lingering or modify system-wide WSL configuration. On macOS and Windows, the host entry MAY initialize and configure the user-scoped dedicated Podman Machine through the installed `podman` CLI without privilege escalation or modifying `.wslconfig` or `~/.config/containers/containers.conf`.

#### Scenario: Podman missing or rootless unavailable
- **WHEN** Podman is absent or the engine cannot operate rootlessly
- **THEN** setup stops before image operations and reports the prerequisite and next action
- **AND** no package manager, sudo command or rootful fallback runs

#### Scenario: Unsupported restricted platform
- **WHEN** the selected restricted mode fails the existing platform or enforcement prerequisites
- **THEN** setup reports that mode as unavailable and does not publish a ready configuration or select unrestricted mode automatically

#### Scenario: Dedicated Podman Machine preparation stays user-scoped
- **WHEN** macOS or Windows setup initializes or configures the dedicated `sandboxes` Podman Machine
- **THEN** it uses only the installed user-scoped `podman` CLI and writes shared machine settings under the user's `~/.config/sandboxes/machine.json`
- **AND** it does not install packages, escalate privileges, edit `~/.config/containers/containers.conf`, or edit `%USERPROFILE%\.wslconfig`

### Requirement: Basic setup questions and defaults
Basic setup SHALL ask for the agent memory, CPU and process limits with respective defaults `4g`, `2` and `512`, then ask whether to trust a host CA bundle with default `no`. When trust is enabled, it SHALL ask for a bundle file with default `/etc/ssl/certs/ca-certificates.crt`. These defaults apply on first setup and reruns. When invoked by the macOS or Windows entry with a host-captured CA trust selection from dedicated machine pre-setup, basic setup SHALL apply that selection without asking for host CA trust a second time, resolving the guest's imported system bundle automatically when enabled while still validating that the file is readable before image preparation.

#### Scenario: Effective default answers
- **WHEN** the user accepts the basic questionnaire defaults
- **THEN** setup records the three specified resource limits and leaves host CA trust disabled
- **AND** it does not ask for a bundle path

#### Scenario: CA opt-in inside a Podman Machine
- **WHEN** the user enables host CA trust during macOS or Windows dedicated machine pre-setup
- **THEN** guest basic setup applies host CA trust without prompting for CA trust again and selects the machine's imported system CA bundle automatically
- **AND** guest advanced setup proposes that imported system CA bundle as the default while still allowing a custom guest-readable bundle path
- **AND** setup requires a readable regular file before preparing images under the selected trust settings

#### Scenario: Basic setup skips advanced questions
- **WHEN** the user runs basic setup with a usable service
- **THEN** the only guest questions are the basic questionnaire (excluding the already-answered host CA question when provided by macOS or Windows pre-setup) and any outstanding acknowledgement for the selected network mode
- **AND** authentication uses the existing credentials or prints pending instructions without asking to log in
