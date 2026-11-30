# Toolchain library delta

## MODIFIED Requirements

### Requirement: Release catalog of reviewed recipes
The protected release SHALL contain a shared catalog of reviewed recipes. `add <name>` (without `/` and not ending in `.json`) SHALL install the compatible catalog recipe for the verified Linux launch engine architecture; other arguments SHALL be read as recipe files. Catalog recipes SHALL use only digest-pinned images and HTTPS archive URLs with SHA-256, and language recipes (`go`, `maven3.9`, `python3.13`, `node24`, `rust`) SHALL declare optional mirror profile names and mirror guidance notes. `list` SHALL show uninstalled catalog recipes and distinguish those without a compatible variant.

#### Scenario: Toolchain by name
- **WHEN** the operator runs `--container-toolchain add java21` on an engine with a compatible recipe
- **THEN** the release's `java21` recipe is installed, with no recipe file and no environment variable

#### Scenario: Language catalog recipes document mirror profiles
- **WHEN** the operator inspects or installs `go`, `maven3.9`, `python3.13`, `node24`, or `rust` from the release catalog
- **THEN** each recipe declares its matching optional mirror profile name in `registries` (`go`, `maven-central`, `pypi`, `npm`, `crates-io`) and carries up-to-date dependency mirror notes instead of claiming downloads require unrestricted networking

#### Scenario: Unknown name
- **WHEN** the operator runs `--container-toolchain add jav21`
- **THEN** the command fails naming the available catalog recipes, without fetching anything

#### Scenario: Installed copy without the checkout
- **WHEN** the Windows checkout was deleted after `--container-install` and the operator runs `sandbox-container --container-toolchain add go` on an engine with a compatible recipe
- **THEN** the catalog recipe from the installation in the machine is installed

#### Scenario: Available recipes listed
- **WHEN** the operator runs `--container-toolchain list` on an engine compatible with the listed recipes and only `java21` installed
- **THEN** the output lists `java21` as installed and the other catalog recipes as available

#### Scenario: Native ARM64 toolchain
- **WHEN** a Linux aarch64 guest adds a catalog recipe with a native variant
- **THEN** the catalog selects that variant's pinned image or archives for the guest
- **AND** the recipe retains its documented mirror profile and guidance where applicable

#### Scenario: Catalog recipe has no compatible variant
- **WHEN** the operator asks to add a catalog recipe with no reviewed inputs for the verified engine architecture
- **THEN** the command identifies the recipe and architecture before fetching or modifying the library
- **AND** the catalog lists the recipe as unavailable for that architecture
