# Spec Delta

## MODIFIED Requirements

### Requirement: Package-source trust bootstrap uses pinned inputs and opt-in host CA
Before Debian `ca-certificates` is installed, the recipe SHALL verify HTTPS package fetches with roots from the digest-pinned base image, plus the operator's selected CA bundle only when host CA trust is enabled. It SHALL add no image, digest or download input. It SHALL remove the bootstrap bundle in the same build step, and the built image SHALL contain Debian `ca-certificates`.

#### Scenario: No bootstrap residue
- **WHEN** a user lists the bootstrap bundle path inside a container started from the runtime image
- **THEN** the file does not exist
- **AND** the Debian `ca-certificates` package is installed

#### Scenario: Host CA trust disabled
- **WHEN** setup or `--hull-build` builds the runtime image with host CA trust disabled
- **THEN** the build receives no host CA bundle and verifies only against the base image's roots

#### Scenario: TLS-intercepting network with host CA trust
- **WHEN** setup or `--hull-build` builds the runtime image with host CA trust enabled and a CA bundle that includes the network's interception CA
- **THEN** the build receives that bundle only as a build secret, the HTTPS package fetches verify against it, and the build completes

#### Scenario: Host CA bundle is not persisted
- **WHEN** a user searches a container started from an image built with host CA trust enabled
- **THEN** neither the bootstrap bundle nor the build secret is present in the image

### Requirement: Pinned input updates follow explicit maintenance
Documentation SHALL describe the update procedure:
- change the recorded versions or base digest;
- rebuild with exact `HULL_CORE_MAINTENANCE=1`;
- rerun setup or qualification;
- record the outcome in the validation record.

Runtime sessions SHALL NOT update the pinned inputs.

#### Scenario: Maintainer updates a pinned input
- **WHEN** a maintainer follows the documented procedure to move to a new OpenSpec version or base digest
- **THEN** the procedure requires maintenance authorization for the build, a dated validation entry and requalification of restricted installations

### Requirement: The runtime image starts Bash
The runtime image SHALL use `bash` as its entrypoint and SHALL contain no agent CLI. Its home SHALL be `/hull-home`, created in a layer with the `/workspace` working directory.

#### Scenario: Image entrypoint
- **WHEN** a container is started from the runtime image without a command
- **THEN** Bash runs with `HOME=/hull-home`

#### Scenario: No agent CLI
- **WHEN** the unit suite inspects the image recipe
- **THEN** it finds no agent CLI package such as `@anthropic-ai/claude-code`
