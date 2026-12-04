## ADDED Requirements

### Requirement: Portable host wrapper preferences for machine recovery
When a host sandbox data directory is active, setup SHALL save versioned non-secret portable preferences (`schema_version: 1`: `wrapper`, `network`, `auth`, `state_mode`, `yolo`, `worktree`, budgets, `run_timeout`, `trust_ca`) atomically to `<host_root>/<wrapper>/preferences.json` upon activation. On a fresh machine with no guest `setup.json`, setup SHALL validate and load `preferences.json` to seed defaults without auto-migrating guest credentials.

#### Scenario: Portable preferences saved on activation
- **WHEN** setup activates a release with a host sandbox data directory active
- **THEN** setup writes `<host_root>/<wrapper>/preferences.json` atomically with `schema_version: 1`, matching `wrapper`, and only non-secret portable settings (omitting guest-local paths, image IDs, and credentials)

#### Scenario: Fresh Podman Machine seeds defaults from host preferences
- **WHEN** the Podman Machine was recreated so no guest `setup.json` exists, `<host_root>/<wrapper>/preferences.json` exists, and the operator runs `--container-setup` or `--container-advanced-setup`
- **THEN** setup validates `preferences.json`, seeds the questionnaire defaults (including `state_mode` mapping to `<host_root>/<wrapper>/config` or `<host_root>/<wrapper>/state`, `worktree`, `auth`, and saved budgets/lifetime in advanced setup), and neither copies nor imports guest-local credentials

#### Scenario: Malformed or untrusted host preferences refused
- **WHEN** `<host_root>/<wrapper>/preferences.json` is a symlink, has an unsupported schema version, contains unknown fields, mismatches the wrapper name, or fails privacy validation
- **THEN** setup fails naming `preferences.json` before mutating installation state or preparing images

### Requirement: Post-setup saved toolchain restore prompt
After setup activates a release and finishes re-verification while a host sandbox data directory is active, if `<host_root>/shared/toolchains/` holds saved recipes not installed in the guest library, setup SHALL list them and offer interactively to restore them. Declining or encountering a restore failure SHALL NOT fail or roll back the activated release.

#### Scenario: Operator accepts post-setup toolchain restore
- **WHEN** setup activates a release on a fresh machine while `<host_root>/shared/toolchains/` contains saved recipes absent from the guest library and the operator answers yes
- **THEN** setup invokes `--container-toolchain restore` using the activated release so missing toolchains are installed in dependency order and verified against the new runtime image

#### Scenario: Operator declines post-setup toolchain restore
- **WHEN** saved host toolchain recipes are missing from the guest library and the operator declines the post-setup restore prompt
- **THEN** setup completes normally, keeps the activated release ready, and prints the `<command> --container-toolchain restore` command for later use

#### Scenario: Restore failure does not roll back the activated sandbox
- **WHEN** the operator accepts the post-setup restore prompt and one or more saved recipes fail to restore (for example due to a missing local archive or offline failure)
- **THEN** setup reports the restore failure and retry command, keeps the activated release ready, and does not roll back the sandbox installation

#### Scenario: No prompt when all saved toolchains are already installed
- **WHEN** no host recipe directory exists or every saved recipe under `<host_root>/shared/toolchains/` is already present in the guest library
- **THEN** setup displays no toolchain restore prompt

## MODIFIED Requirements

### Requirement: Workflow questionnaire with explicit defaults
Basic setup SHALL select `provider` wherever the profile supports it and `mirror` otherwise. For choices omitted from the basic questionnaire, it SHALL resolve the defaults the advanced questionnaire would offer, including compatible saved settings (and host `preferences.json` on a fresh Podman Machine), subject to the basic overrides for networking, resources, CA trust and YOLO. When a host sandbox data directory is active, default shared configuration SHALL be `<host_root>/<wrapper>/config` and default isolated state SHALL be `<host_root>/<wrapper>/state`. Advanced setup SHALL offer the existing conditional choices and saved answers.

#### Scenario: First basic setup
- **WHEN** a profile is installed for the first time through basic setup
- **THEN** setup selects its first declared authentication method for `provider`, or no authentication for `mirror`
- **AND** it uses shared state (`<host_root>/<wrapper>/config` when a host sandbox data directory is active, or `~/.config/<wrapper>` on native Linux), the current workspace and the default installation, command and runtime paths

#### Scenario: Basic rerun over advanced preferences
- **WHEN** basic setup reruns over an installation with a saved mode different from the basic selection
- **THEN** basic setup chooses the mode according to profile support
- **AND** it retains applicable defaults for the other omitted settings, including a supported saved provider method

#### Scenario: First setup choices
- **WHEN** advanced setup runs with a reachable or startable same-host service
- **THEN** it offers `offline`, `mirror` and `unrestricted`, and includes `provider` when authentication methods exist
- **AND** it retains the existing fresh network defaults of `provider` with the first declared method or `offline` without provider support, and offers saved choices on rerun
- **AND** it explains and collects the existing network, authentication, state, scope, paths, CA trust and authority choices where applicable

#### Scenario: Provider selected
- **WHEN** advanced setup selects provider mode for a profile with declared methods
- **THEN** it offers the applicable authentication methods and uses the selected method's protected policy profile without requiring an API key in setup

#### Scenario: Previously saved network mode
- **WHEN** advanced setup reruns with saved preferences and a reachable or startable service
- **THEN** its network question proposes the saved mode, including explicit offline

### Requirement: Protected complete installation
Setup SHALL prepare all files needed for the selected workflow in a native installation outside writable workspace, worktree-parent and state trees, including the shared launcher core and the agent launcher part. It SHALL validate ownership, ancestor permissions and overlaps, create missing private directories, and refuse unsafe existing paths without recursive permission repair, credential imports, relabeling or added privileges. When a host sandbox data directory is active, setup SHALL allow the wrapper's own state mounts inside `<host_root>/<wrapper>/` and `<host_root>/shared/<shared_dir>` while keeping workspaces outside `<host_root>` and isolating state mounts from `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, and sibling wrapper directories. Managed launches SHALL verify the entry script, the launcher core and the agent launcher part as protected files. Setup and its smoke checks SHALL ignore host values of `SANDBOX_CONTAINER_ENV_VARS` and `SANDBOX_CONTAINER_READONLY_STATE`.

#### Scenario: Checkout on a Windows mount
- **WHEN** setup runs from a checkout on a permission-emulating Windows filesystem and the user selects a valid native installation
- **THEN** it copies the required installation inputs to native storage and validates them there
- **AND** it does not require executing a compiled guard on the source mount

#### Scenario: Unsafe installation or state path
- **WHEN** a chosen path has unsafe ancestors, cannot enforce private permissions (and is not under a Windows host-NTFS-ACL-verified sandbox root on `drvfs`), or overlaps an application-writable mount
- **THEN** setup identifies the path and fails without modifying existing permissions or claiming completion

#### Scenario: Host sandbox control and sibling paths stay isolated from state mounts
- **WHEN** setup or a managed launch with `<host_root>` active selects a state directory that equals `<host_root>`, `<host_root>/<wrapper>`, or `<host_root>/shared`, or overlaps `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's subtree
- **THEN** validation fails before image preparation or container launch naming the conflicting path

#### Scenario: Installed launcher core
- **WHEN** setup completes an installation
- **THEN** the release contains `launcher/core.sh` and `agent/launcher.sh` as protected files, and a managed launch refuses a release where either is writable by others
