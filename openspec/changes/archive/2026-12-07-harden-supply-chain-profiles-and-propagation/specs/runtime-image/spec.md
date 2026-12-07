# runtime-image Spec Delta

## ADDED Requirements

### Requirement: Build-time npm packages trust opt-in host CA and disable lifecycle scripts
Global `npm install` steps in `Containerfile` SHALL honor the optional `build-ca` secret via `NODE_EXTRA_CA_CERTS` when non-empty, SHALL pass `--ignore-scripts` for pure-JS packages such as `@fission-ai/openspec`, and SHALL align the pinned base image digest with the wrapper family so default toolchains remain shared across `hull-core` and wrappers.

#### Scenario: Build with host CA trust enabled
- **WHEN** `Containerfile` builds with a non-empty `build-ca` secret
- **THEN** both `apt-get` and `npm install` receive the host CA bundle without persisting it in image layers

#### Scenario: OpenSpec installed without root postinstall scripts
- **WHEN** `Containerfile` installs `@fission-ai/openspec`
- **THEN** `npm install` runs with `--ignore-scripts`
