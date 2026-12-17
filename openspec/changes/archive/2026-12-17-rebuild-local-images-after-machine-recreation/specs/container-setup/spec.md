## MODIFIED Requirements

### Requirement: Setup stops on an old-format store with image toolchains
When the store marker reads `true` and an installed toolchain lists an image, setup SHALL stop before preparing anything, keep the current release, and convert or rebuild nothing. Its message SHALL name those toolchains and the platform's rebuild steps: on macOS and Windows, remove the dedicated Podman machine, rerun setup, restore, and rebuild local images; on native Linux, remove the image toolchains, rerun setup and add them again. `docs/setup.md` SHALL describe this one-time rebuild.

#### Scenario: Machine host with image toolchains
- **GIVEN** a macOS or Windows installation whose store marker reads `true` and whose library lists an image toolchain
- **WHEN** the operator runs setup for a release with this change
- **THEN** setup stops before preparing images, names the image toolchains, the machine removal and the restore that the rerun offers, and the current release stays active

#### Scenario: Native Linux with image toolchains
- **GIVEN** a native Linux installation whose store marker reads `true` and whose library lists the image toolchains `a` and `b`
- **WHEN** the operator runs setup for a release with this change
- **THEN** setup stops before preparing images, names `a` and `b` with the remove, rerun and add steps, and the current release stays active

#### Scenario: Upgrade guide
- **WHEN** an operator reads the upgrade guidance in `docs/setup.md`
- **THEN** it states that the first release with kernel overlay storage needs the image store rebuilt once, and gives the machine-host and native Linux steps

#### Scenario: Machine host with local-image toolchains
- **GIVEN** a macOS or Windows installation whose store marker reads `true` and whose library lists `al2023-systemd` with a local image and `rocky9-systemd` with a digest-pinned image
- **WHEN** the operator runs setup
- **THEN** the message names `al2023-systemd` as a toolchain the restore cannot bring back, with the step to build its image again in the new machine and add the recipe that build writes, and does not name `rocky9-systemd` that way
