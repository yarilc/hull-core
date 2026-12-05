# Proposal

## Why

The workspace change `rename-to-hull` (in the workspace root's OpenSpec) renames the launcher family to hull, and gives its reasons. This repository is the reference and the source of every shared component, so its rename comes first: the wrappers then adopt its first renamed release, `hull-ref-1`.

## What Changes

- **BREAKING** The reference becomes `hull-core`:
  - entry scripts `hull-core.sh` and `hull-core.ps1` and managed command `hull-core`;
  - environment prefix `HULL_CORE`, label namespace `io.hull-core`;
  - images `localhost/hull-core`, `-egress`, `-guard-toolchain` and `-engine`, and state name `hull-core-egress`;
  - configuration home `.config/hull-core`, display name `Hull core`.
- **BREAKING** The shared components use the hull namespace:
  - the `hull` Podman Machine, `~/.config/hull` and `%LOCALAPPDATA%\hull`;
  - the `hull-toolchains` and `hull-mirrors` libraries and `.hull-mirrors.json`;
  - `/hull-home`, `/opt/hull-egress`, `/run/hull-egress`, `/tmp/hull-runtime`, `hull-egress-guard` and the `hull-engine` names;
  - shared `HULL_*` variables, with `HULL_` as the neutral prefix that toolchains may not set;
  - `--hull-*` options.
- **BREAKING** The launcher gives `--container-*` arguments no special meaning and reads no `SANDBOX_*` variable.
- The reference tools, tests and docs name the siblings `hull-amber`, `hull-jade`, `hull-cobalt`, `hull-slate` and `hull-quartz`. Release tags become `hull-ref-N`, starting at `hull-ref-1`.
- Agent profiles can declare harness metadata, the harness's full name and vendor. Templates render the product name as the title, describe the harness, and add a non-affiliation notice for profiles that declare authentication methods.
- A new reference tool, `tools/legacy-names.py`, fails when a current-state file of `hull-core`, a wrapper or a toolchain checkout names an old product, prefix, option, path or tag. History stays out of the scan. The adoption checklist runs it on wrappers.
- History stays unchanged: archived changes, `docs/validation.md`, parity history cells and the `sandbox-ref-*` tags. Internal code identifiers also keep their names, for example `host_sandbox_dir`, `WRAPPER_HOST_SANDBOX_DIR` and `tests/sandbox_profile.py`.

## Capabilities

### New Capabilities

None. The family naming contract lives in the workspace change's `product-naming` spec.

### Modified Capabilities

Every capability except `test-selection` has requirements that name an old identifier. The renamed names are:

- `adoption-runner`: tool names and tags.
- `change-validation`: shared test variables.
- `container-isolation`: session home, configuration and variables.
- `container-launcher`: entry, options and variables; old option names lose their meaning.
- `container-setup`: options, machine, data and state names.
- `dependency-mirror`: libraries, selection file and in-container client paths.
- `host-ca-trust`: CA bundle path and variables.
- `macos-launcher`: machine, data, share marker and command names.
- `mirror-validation`: tool and checkout names, without the old release tag.
- `network-egress`: guard and egress paths and the neutral prefix.
- `persistent-state`: configuration and state locations and variables.
- `reference-propagation`: sibling names and `hull-ref-N` tags. It also adds harness-based titles and notices, and the legacy-name check.
- `runtime-image`: image names and paths.
- `session-container-engine`: engine names and paths.
- `shared-launcher`: sibling names. It also adds harness metadata in the profile and the rule that keeps shared variables outside product prefixes.
- `toolchain-library`: options, library names, and the neutral `HULL_` prefix, which now covers product settings.
- `unit-test-runner`: test variables.
- `windows-installation`: options, installation and machine names.
- `windows-launcher`: options, machine, distribution and data names.
- `workspace-mounts`: options and variables.

## Impact

- Code: `launcher/`, `network/`, `setup/`, entry scripts, `agent/`, `Containerfile`, `tools/`, `tests/` (with fixtures), `docs/templates/` and the rendered docs, and `docs/*.md` contracts.
- The six capability groups of shared files change. Every wrapper adopts them through `adopt-hull-ref-1` (workspace change, group 4).
- Tests and tools find siblings by the new directory names, which the workspace change already moved.
- The validation selection is cross-cutting, so the change runs the full selection.
