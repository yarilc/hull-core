## Why

Every Hull runtime image installs the OpenSpec CLI (`@fission-ai/openspec`),
and the reference and the Claude Code wrapper mount the host's
`~/.config/openspec` into every session. OpenSpec is one operator's workflow
choice, not a sandbox feature: other operators may not use it. Optional tools
belong in the operator-managed toolchain library, which adds tools without
rebuilding the image, opening the network or granting host access.

Tools in the library cannot keep data between sessions today. In shared state
mode the session home is an ephemeral tmpfs. Only the wrapper's configuration
directory and its profile's `shared_dirs` persist. Moving OpenSpec out of the
image therefore needs a generic way for toolchains to persist their own
configuration and data. Future toolchains need the same thing.

## What Changes

- **BREAKING** The runtime image no longer installs `@fission-ai/openspec`.
  `OPENSPEC_VERSION` leaves the `Containerfile`. Node.js stays in the image,
  because it comes with the shared base image, which the agent CLIs and the
  package-source trust bootstrap use. No Debian package was installed only for
  OpenSpec, so none is removed.
- **BREAKING** The reference profile no longer declares `.config/openspec` in
  `shared_dirs`. Sessions no longer share OpenSpec configuration with the
  host's own `~/.config/openspec`. The release notes state this. There is no
  automatic migration.
- Add **toolchain state**. A recipe can declare home-relative paths whose
  content persists. The launcher mounts one private host directory per
  declared path, read/write, at that path below `/hull-home`, so the tool
  finds its data where it expects it, without any environment override.
  - Host location: `~/.config/hull-toolchain-state/<toolchain>/<path>`, or
    `<host_root>/shared/.config/hull-toolchain-state/...` on macOS and
    Windows.
  - Declared paths must lie strictly below `.config/`, `.local/share/`,
    `.local/state/` or `.cache/`.
  - Declared paths must not overlap a reserved path: `.config/hull-*`, the
    running wrapper's configuration directory, its `shared_dirs`, its
    `agent_mounts` destinations, or another toolchain's state.
  - Isolated state mode adds no mounts, because the isolated home already
    persists these paths.
  - Read-only state mode mounts existing state directories read-only and
    skips missing ones.
  - `--hull-toolchain remove` keeps the state data.
- Recipes that declare `state` use **recipe schema 3**. A wrapper that does
  not support the field rejects the recipe instead of ignoring it.
- A state conflict found at launch **stops the session**. The error names
  every conflict: the toolchain and its version, the declared path, the
  owner of the conflicting path, and the host and container paths. It also
  gives the remedies: fix and re-add the recipe, remove the toolchain, or
  launch with `HULL_CORE_TOOLCHAINS=0`.
- Add `--hull-toolchain check <recipe.json>`. It validates a recipe offline,
  with no fetch and no installation. It checks the schema, the state rules,
  and a **family reserved-path table** that lists the configuration
  directories, `shared_dirs` and `agent_mounts` destinations of all six
  products. Toolchain kits run it in their tests, so conflicts surface before
  a recipe is published. `add` runs the same validation before fetching
  anything.
- Document the OpenSpec toolchain. It will come from a new
  `openspec-toolchain` kit, a separate repository and change:
  - pinned Node.js from nodejs.org, outside `PATH`;
  - a locally built bundle of OpenSpec and its dependencies;
  - `default: true`;
  - `OPENSPEC_NO_UPDATE_CHECK=1`;
  - state for `.config/openspec`, `.local/share/openspec` and
    `.local/state/openspec`.

## Capabilities

### New Capabilities

- `toolchain-state`: persistent per-toolchain state. Covers recipe
  declaration, allowed and reserved home paths, the host layout, launch-time
  mounts in each state mode, launch-time conflict detection and its error,
  the family reserved-path table, and data retention on `remove`.

### Modified Capabilities

- `runtime-image`: the image installs no OpenSpec CLI. Pinned npm inputs and
  the update procedure no longer mention OpenSpec.
- `persistent-state`: shared mode no longer mounts host OpenSpec
  configuration. Isolated-mode checks no longer name `.config/openspec`.
- `toolchain-library`:
  - recipe schema 3 with the `state` field;
  - the `check` subcommand;
  - `add` validates state against the reserved paths and the installed
    toolchains;
  - snapshots keep the recipe's schema.
- `container-isolation`: the capability-drop scenario no longer names
  OpenSpec as an image tool.

## Impact

- **hull-core (this change):**
  - `Containerfile`;
  - `agent/profile.json`, `agent/launcher.sh` and `agent/policies/default.json`;
  - `setup/toolchains.py` (schema 3, `state`, `check`, `launch-env` state
    output);
  - `launcher/core.sh` (state mounts and conflict errors);
  - the macOS and Windows entries (forwarding `check`);
  - a new family reserved-path table;
  - the tests: `test_image_pins.py`, `image-smoke.sh`, `test_runtime.py`,
    `test_toolchains`, `test_launcher.py`, and the fixtures that use
    `.config/openspec`;
  - the docs: README, `toolchains.md`, `security.md`, `setup.md`, `macos.md`,
    `windows.md`, `launcher-contract.md` and help templates;
  - `AGENTS.md` and `CHANGELOG.md`.
- **Wrappers (adoption after a `hull-ref-*` tag):**
  - all five remove OpenSpec from their `Containerfile` and their image tests;
  - `hull-amber` also removes `.config/openspec` from its `shared_dirs`;
  - all five rebuild their images under maintenance;
  - the profile change must ship in the same adoption as the shared code.
    Otherwise the OpenSpec toolchain's state conflicts with amber's shared
    directory and amber sessions stop.
- **Outside this repository (separate changes):**
  - the new `openspec-toolchain` kit;
  - the workspace specs `shared-runtime-base` (OpenSpec is no longer a pinned
    input) and `product-naming` (`hull-toolchain-state` is a family host
    name).
- **Operators:**
  - every image rebuilds, because the build inputs change;
  - operators who use OpenSpec register the toolchain;
  - OpenSpec configuration in hull sessions starts empty.
