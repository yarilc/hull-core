## MODIFIED Requirements

### Requirement: Runtime image inputs are pinned
The image recipe SHALL install no npm package, no OpenSpec CLI and no agent CLI. It SHALL reference the base image by registry digest, using the same pinned base as the agent wrappers, so that default toolchains verified on that base stay shared across the family. No floating tag, `latest` specifier or version range SHALL select an image input.

#### Scenario: Build uses recorded versions
- **WHEN** the image is built under explicit maintenance authorization
- **THEN** the base layer comes from the recorded digest
- **AND** `openspec` is not on the image's `PATH` and no global npm package besides the base image's own `npm` and `corepack` is installed

#### Scenario: Unpinned input is rejected by tests
- **WHEN** the recipe references the base image without a digest, or installs an npm package
- **THEN** the credential-free unit suite fails

### Requirement: Image package sources use verified HTTPS
The runtime image recipe SHALL fetch Debian packages only from `https://` sources, with TLS peer verification enabled for every fetch. The build SHALL NOT require outbound port 80 and SHALL NOT fall back to plain HTTP. The built image SHALL keep HTTPS Debian sources.

#### Scenario: Host blocks outbound port 80
- **WHEN** the runtime image is built under maintenance authorization on a host where outbound TCP 80 is blocked and HTTPS to the Debian and container registries is reachable
- **THEN** the build completes

#### Scenario: Built image keeps HTTPS sources
- **WHEN** a user inspects the Debian source configuration inside a container started from the runtime image
- **THEN** every Debian source URI uses `https://`

#### Scenario: Insecure transport is rejected by tests
- **WHEN** the recipe uses a plain-HTTP Debian source or disables apt TLS peer or host verification
- **THEN** the credential-free unit suite fails and names the violation

### Requirement: Pinned input updates follow explicit maintenance
Documentation SHALL describe the update procedure:
- change the recorded versions or base digest;
- rebuild with exact `HULL_CORE_MAINTENANCE=1`;
- rerun setup or qualification;
- record the outcome in the validation record.

Runtime sessions SHALL NOT update the pinned inputs.

#### Scenario: Maintainer updates a pinned input
- **WHEN** a maintainer follows the documented procedure to move to a new base digest
- **THEN** the procedure requires maintenance authorization for the build, a dated validation entry and requalification of restricted installations

## REMOVED Requirements

### Requirement: Build-time npm packages trust opt-in host CA and disable lifecycle scripts
**Reason**: The reference image no longer runs `npm install`. OpenSpec moves to the operator toolchain library, and the image installs no other npm package. The base-alignment rule moves into "Runtime image inputs are pinned", and host CA trust for Debian fetches stays in "Package-source trust bootstrap uses pinned inputs and opt-in host CA".
**Migration**: Operators who use OpenSpec register the OpenSpec toolchain from the `openspec-toolchain` kit with `--hull-toolchain add`. Wrappers that still install an agent CLI with npm keep this rule in their own `runtime-image` spec.
