## MODIFIED Requirements

### Requirement: Network modes from setup, without delegation
On Windows the entry SHALL pass `<P>_NETWORK` unset, `unrestricted`, `offline`, `mirror` or, when the profile declares authentication methods, `provider` to the launcher, and SHALL accept `--container-qualify`. It SHALL exit with status 1, before running WSL, when `<P>_PODMAN` is exactly `1`, with the launcher's message that host Podman delegation was removed and image toolchains replace it. Restricted launches SHALL run the managed bootstrap and per-launch checks.

#### Scenario: Offline session
- **WHEN** setup prepared offline networking in the machine and the user launches the entry from a project directory
- **THEN** the session starts with `network mode=offline` through the machine's launch service and has no network access

#### Scenario: Provider session
- **WHEN** an agent wrapper's setup prepared provider networking in the machine
- **THEN** the session starts with `network mode=provider` and reaches approved provider hosts through CONNECT and active dependency repositories through the read-only mirror

#### Scenario: Restricted mode without a prepared installation
- **WHEN** `$env:<P>_NETWORK='offline'` is set but setup prepared only unrestricted networking
- **THEN** the launch exits with status 1 and the launcher's setup guidance, before any engine query
- **AND** the guidance names `<name>.ps1 --container-setup` from Windows, not the wrapper path in the distribution

#### Scenario: Qualification
- **WHEN** the user runs `<name>.ps1 --container-qualify` after an offline setup
- **THEN** the fixed qualification runs in the machine and reports its status

#### Scenario: Delegation requested
- **WHEN** `$env:<P>_PODMAN='1'` is set
- **THEN** the entry exits with status 1 stating that delegation was removed and pointing to image toolchains, and WSL runs nothing

#### Scenario: Session with library images
- **WHEN** the library in the machine holds an image toolchain and the user launches an offline session from Windows
- **THEN** the session has its container engine in the machine and runs the image offline

#### Scenario: Mirror session and qualification
- **WHEN** a reference setup in the machine prepares mirror networking and the operator invokes the entry to qualify or launch it
- **THEN** qualification runs through the machine's normal restricted path and the launched session reports `network mode=mirror`
- **AND** `--container-mirror` arguments reach the host management command in the same machine

#### Scenario: Mirror mode requested before preparation
- **WHEN** a Windows invocation explicitly selects mirror mode without a compatible protected installation
- **THEN** it returns setup guidance for the Windows entry before application execution

#### Scenario: Managed launch on a new WSL kernel boot
- **WHEN** a managed Windows invocation starts a prepared machine whose current Linux boot has no matching evidence for the selected restricted mode
- **THEN** the guest bootstrap runs the fixed qualification before launching the application, under the same machine session lease
- **AND** if the WSL kernel and all other identity fields still match a reusable report, the bootstrap reuses it
