## ADDED Requirements

### Requirement: Pinned CLI matches the tested policy version
When the runtime image pins an agent CLI, its recorded version SHALL equal the CLI version recorded in the protected network policy's tested metadata. A version change SHALL update both in the same change and record the tested version in the validation record.

#### Scenario: Pinned CLI and policy agree
- **WHEN** the runtime image pins an agent CLI version and the protected policy's `tested.cli` records that version
- **THEN** the credential-free consistency check passes

#### Scenario: Pinned CLI and policy disagree
- **WHEN** the image recipe's pinned CLI version differs from the protected policy's `tested.cli`
- **THEN** the credential-free consistency check fails naming both values

### Requirement: Proxy image acquisition requires maintenance and a digest
Mirror and provider modes SHALL use the immutable egress proxy image named by `HULL_CORE_EGRESS_IMAGE`. An absent proxy image SHALL be pulled only with exact `HULL_CORE_MAINTENANCE=1` and only when the image reference is pinned by digest. Otherwise startup SHALL fail with maintenance guidance before the application executes.

#### Scenario: Proxy image absent without authorization
- **WHEN** the proxy image is absent and maintenance is not authorized or the reference has no digest
- **THEN** startup fails without pulling and names the required operator action

### Requirement: Restricted sessions use an immutable runtime image identity
Offline, mirror and provider launches SHALL resolve the selected runtime image to its immutable image ID before preparation and SHALL create the agent container from that ID. An unresolvable or malformed identity SHALL stop startup. Unrestricted launches MAY keep using the image name.

#### Scenario: Image tag moves during a launch
- **WHEN** the selected tag is rebuilt after a restricted launch has resolved its identity
- **THEN** the session and its qualification check use the resolved ID, not the moved tag

#### Scenario: Identity cannot be resolved
- **WHEN** image inspection fails or returns a malformed ID in a restricted mode
- **THEN** startup fails before agent execution

### Requirement: Separate runtime and session engine images
The runtime image and the session container engine image SHALL remain separate images with distinct inputs and lifecycles. The engine image name SHALL derive from the profile's `images.agent` with the `-engine` suffix, and setup SHALL prepare it without modifying the runtime image. Runtime builds SHALL remain independent of the session engine image. A missing engine image SHALL stop an engine-required launch with setup guidance or the engine opt-out.

#### Scenario: Derived engine image name
- **WHEN** guided setup prepares the session container engine for a profile
- **THEN** setup builds and records the profile's engine image without modifying its agent image

#### Scenario: Required engine image is missing
- **WHEN** a session starts without the engine opt-out and the engine image is missing
- **THEN** the launch stops with guidance to rerun setup or set the engine opt-out, before the application starts

### Requirement: The runtime image home and working directory
The runtime image SHALL set `HOME=/hull-home`, created in a layer, and use `/workspace` as its working directory. The image home SHALL hold no credentials.

#### Scenario: Image home
- **WHEN** a container is started from the runtime image
- **THEN** `HOME` is `/hull-home`, the working directory is `/workspace`, and `/hull-home` holds no credentials

### Requirement: The runtime image provides the common toolset
The runtime image SHALL install the Debian packages `bash`, `bzip2`, `ca-certificates`, `coreutils`, `curl`, `diffutils`, `file`, `findutils`, `gawk`, `git`, `grep`, `jq`, `less`, `patch`, `podman`, `procps`, `ripgrep`, `sed`, `tar`, `unzip`, `util-linux`, `xz-utils` and `zip`. Python 3, Bubblewrap and `nano` have requirements of their own.

#### Scenario: Common toolset
- **WHEN** the image recipe is inspected
- **THEN** it installs every listed package

## MODIFIED Requirements

### Requirement: Runtime image inputs are pinned
The image recipe SHALL install no OpenSpec CLI and SHALL reference the base image by registry digest, using the same pinned base as the other wrappers, so that default toolchains verified on that base stay shared across the family. Any agent CLI or npm package it installs SHALL come from pinned inputs. No floating tag, `latest` specifier or version range SHALL select an image input.

#### Scenario: Build uses recorded versions
- **WHEN** the image is built under explicit maintenance authorization
- **THEN** the base layer comes from the recorded digest
- **AND** `openspec` is not on the image's `PATH` and every npm package or agent CLI it installs comes from pinned inputs

#### Scenario: Unpinned input is rejected by tests
- **WHEN** the recipe references the base image without a digest, or installs an unpinned npm package
- **THEN** the credential-free unit suite fails

### Requirement: The runtime image starts Bash
The runtime image SHALL use `bash` as its entrypoint and SHALL contain no agent CLI.

#### Scenario: Image entrypoint
- **WHEN** a container is started from the runtime image without a command
- **THEN** Bash runs

#### Scenario: No agent CLI
- **WHEN** the unit suite inspects the image recipe
- **THEN** it finds no agent CLI package

## REMOVED Requirements

### Requirement: The runtime image sets the default editor
**Reason**: The image `ENV` of `hull-jade`, `hull-quartz` and `hull-slate` sets no editor, so the text is false for them. Every session receives `EDITOR=nano` and `VISUAL=nano` from the shared launcher.
**Migration**: `container-launcher` "Transparent invocation and terminal handling" states the session's editor variables, and its scenario "Locale and proxy forwarding" states that a host editor does not reach the session.
