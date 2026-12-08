# Design

## Context

See proposal.md for motivation. Relevant current state:

- Every product's `Containerfile` starts from the shared digest-pinned
  `node:22-bookworm-slim` base. Each one runs
  `npm install --global --ignore-scripts @fission-ai/openspec@${OPENSPEC_VERSION}`,
  and quartz, slate and cobalt also verify `openspec --version` during the
  build. The reference policy records Node.js as "base image runtime for
  OpenSpec". In amber, jade and quartz, Node also runs the agent CLI. In every
  image, the bootstrap that fetches Debian packages takes its CA roots from
  `node -e ...tls.rootCertificates`.
- The OpenSpec 2.3.0 package is pure JavaScript. It has 13 direct and 65 total
  dependencies, no native `.node` modules, and requires Node.js `>=22.20.0`.
  It keeps state in three XDG locations: `XDG_CONFIG_HOME/openspec`
  (`config.json`), `XDG_DATA_HOME/openspec` (store registry, user schemas)
  and `XDG_STATE_HOME` (skill installer). It runs `git` for stores and
  `npm install -g` for self-update, unless `OPENSPEC_NO_UPDATE_CHECK` is set.
- Toolchain recipes (`setup/toolchains.py`) accept at most 16 sources. They
  allow `default: true` only when every required toolchain is also default,
  and they cannot set `XDG_*`, `HULL_*` or other protected variables. The
  launcher reads the library through `toolchains.py launch-env`, which writes
  one tab-separated line per item (`library`, `path`, `env`, `registry`,
  `store`).
- `core_state` in `launcher/core.sh` mounts the configuration directory and
  every `AGENT_SHARED_DIRS` entry. In shared mode they come from `$HOME` or
  `<host_root>/shared`. In isolated mode they are children of the isolated
  home, which is mounted whole at `/hull-home`. In read-only mode they are
  existing directories mounted `:ro`. The `agent_mounts` hook adds ro and
  tmpfs mounts and checks them against reserved destinations.
- Home paths that the six products use today:

  | Product | Configuration | `shared_dirs` | `agent_mounts` |
  |---|---|---|---|
  | hull-core | `.config/hull-core` | `.config/openspec` | none |
  | hull-amber | `.claude` | `.config/openspec` | none |
  | hull-cobalt | `.gemini` | none | none |
  | hull-jade | `.codex` | none | none |
  | hull-quartz | `.pi` | `.agents` | tmpfs `.npm`, ro `.gitconfig` |
  | hull-slate | `.config/opencode` | `.local/share/opencode`, `.cache/opencode`, `.local/state/opencode` | ro `.agents`, ro `/etc/opencode` |

  The core also reserves `ca`. Slate sets the `XDG_*` variables to their
  default locations, so native paths mean the same in every product.

### Spikes run while exploring

| Question | Environment | Command | Result |
|---|---|---|---|
| Can the installed package run after a move? | hull-amber session, Node 22.23.5 | `cp -r /usr/local/lib/node_modules/@fission-ai/openspec /tmp/os-copy && node /tmp/os-copy/bin/openspec.js --version && node /tmp/os-copy/bin/openspec.js list --specs` | `2.3.0`, and the spec list printed |
| Does `openspec --version` need a writable home? | same | `env -i PATH=/usr/local/bin:/usr/bin HOME=/proc/self XDG_CONFIG_HOME=/proc/self openspec --version` | `2.3.0`, exit 0 |
| Does the package contain native modules? | same | `find <pkg> -name '*.node'` | none |
| How large is the dependency tree? | same | `package.json` names under `node_modules` | 65 packages, 22 MB |

## Goals / Non-Goals

**Goals:**
- Make the runtime images free of OpenSpec without changing the shared base
  or any other image input.
- Give toolchains persistent state that is generic, transparent to the tool
  and fail-closed, so a recipe author learns about a conflict before
  publishing.
- Keep the shared code free of agent identifiers, with one reviewed
  exception: the family reserved-path table (D6) must name every product and
  its home paths, which are agent identifiers.

**Non-Goals:**
- Removing Node.js or npm from the images.
- Building or publishing the OpenSpec toolchain. That belongs to the
  `openspec-toolchain` kit. Its release distribution will be decided later.
- Migrating existing `~/.config/openspec` content.
- State for image-only toolchains.
- Resolving the other differences between wrappers, such as their
  inconsistent `shared_dirs` (see Open Questions).

## Decisions

### D1. Keep Node.js in the image and remove only the OpenSpec package

Node.js arrives with the shared base `node:22-bookworm-slim`; no step installs
it. Removing it would require a different base for hull-core, cobalt and
slate. That would break the single-base rule of the workspace spec
`shared-runtime-base`, split the toolchain library's verified base across
products, and require a new CA bootstrap for Debian packages. No Debian
package exists only for OpenSpec.
- **Alternative: a Debian base for products without a Node.js agent.**
  Rejected for this change. If wanted, it needs a separate change to the
  base.

### D2. The OpenSpec toolchain bundles its own Node.js

The recipe has two sources:
1. the pinned nodejs.org archive for the host architecture, extracted to
   `node/`, which is not on `PATH`;
2. a bundle built by the kit with `npm ci --ignore-scripts` from a committed
   lockfile, extracted to `lib/openspec/`, with a `bin/openspec` script that
   runs `node/bin/node lib/openspec/bin/openspec.js`.

`path` is `["bin"]`, so the toolchain exposes `openspec` and not `node`. This
keeps the toolchain independent of the image's Node version, at about 117 MB
more per architecture.
- **Alternative: use the image's Node through `#!/usr/bin/env node`.**
  Smaller, with one archive for both architectures, but tied to the base
  image. Rejected by the operator.
- **Alternative: one source per npm package.** Impossible: 65 packages
  exceed the 16-source limit.
- **Alternative: `requires: ["node24"]`.** Not allowed, because a default
  toolchain cannot require a non-default one.

### D3. State is mounted at native paths, not passed through variables

A recipe lists home-relative paths in `state`. For each path, the launcher
mounts a host directory, read/write, at `/hull-home/<path>`. The tool runs
unchanged and finds its data where it always does.
- **Alternative: one area mounted at `/hull-home/.config/hull-toolchain-state`,
  with a wrapper script that points `XDG_*` at it.** Rejected. Child
  processes inherit the variables, so `git` run by OpenSpec would read
  `$XDG_CONFIG_HOME/git/config` instead of the user's file. Each tool would
  also need its own adapter.
- **Cost:** a recipe now chooses writable, persistent home paths. D5
  constrains them, and mounts exist only from the next session after `add`.

### D4. Host layout and state modes

Each path is stored at `<area>/<toolchain>/<path>`:
- `<area>` is `$HOME/.config/hull-toolchain-state` on Linux;
- on macOS and Windows hosts it is
  `<host_root>/shared/.config/hull-toolchain-state`, so state survives
  recreation of the Podman machine.

`hull-toolchain-state` is a family host name, added to the workspace
`product-naming` spec in a separate change. It is distinct from the library
`hull-toolchains` and from the recipe snapshots in `<host_root>/shared/toolchains`.

The launcher creates each directory with the same private-directory,
ownership and label checks as `shared_dirs`, and adds it to `writable_state`.
- **Shared mode:** read/write mounts.
- **Isolated mode:** no mounts, because the isolated home already persists
  the paths. The paths still go through the containment check for isolated
  children.
- **Read-only mode:** existing directories are mounted `:ro`; missing ones
  are skipped, because they are optional tool data rather than required
  configuration.

Mounts are made for every installed toolchain that declares state, whether
default or not, so `. /toolchains/<name>/env.sh` finds its state.
`--hull-toolchain remove` never deletes state.

### D5. Allowed paths and reserved paths

A declared path:
- is a normalized relative path, strictly below `.config/`, `.local/share/`,
  `.local/state/` or `.cache/`;
- has no `..`, empty or absolute segment, and no colon, CR or LF;
- has at most 16 entries per recipe.

It must not equal, contain or lie inside a reserved path:
- `.config/hull-*`;
- the running wrapper's configuration directory, `shared_dirs` and
  `agent_mounts` destinations below the home;
- the family reserved-path table (D6);
- the state of any other installed toolchain, default or not.

The prefixes already exclude `.claude`, `.gemini`, `.codex`, `.pi`,
`.agents`, `.npm`, `.gitconfig` and `ca`. Symlinks are refused on the host,
in the same way as for shared directories.

### D6. Three checkpoints share one validator

`setup/toolchains.py` gets one state validator used in three places:

| Checkpoint | Checks against | On conflict |
|---|---|---|
| `--hull-toolchain check <recipe>` | rules plus the family table | exit 1, all conflicts printed, nothing fetched or installed |
| `--hull-toolchain add` | rules, the family table and the library | refuses before fetching |
| `launch-env` / `core.sh` | rules plus the running wrapper's real paths (configuration, `shared_dirs`, hook destinations, including optional hooks such as quartz's `.gitconfig`) | session stops before the engine starts |

The family table is a JSON file in `setup/` (`setup/family-paths.json`),
shared and propagated. It lists, for each of the six products, the
configuration directory, `shared_dirs` and the possible `agent_mounts`
destinations. A reference test compares it with the sibling checkouts'
profiles and launchers when they are present, and skips each missing sibling
with a message. A wrapper that changes its paths without a table update fails
that test at the next reference run.

Product names such as `hull-amber` and paths such as `.claude` or
`.config/opencode` are agent identifiers, which the literal scan of
`tests/test_alignment.py` refuses in shared files. The table is the one
file that scan skips, by name and with its reason next to the exemption. The
rest of `setup/` stays scanned, and the reference test guards the table's
content.
- **Alternative: keep the table in an unscanned shared directory.** Rejected
  by the operator: the exception would be implicit and need one more shared
  directory.

The launch error names, for every conflict:
- the toolchain and its version, and its recipe snapshot path;
- the declared path;
- the owner of the conflicting path (wrapper configuration, shared
  directory, the hook mount, or another toolchain and its path);
- the host and container paths;
- why the conflict is refused;
- the three remedies and the `check` command;
- the `docs/toolchains.md` anchor.

- **Alternative: skip the mount with a warning.** Rejected by the operator.
  The tool would silently lose persistence.

### D7. Recipe schema 3

`state` is accepted only with `"schema": 3`. Schema 3 is schema 2 plus
`state`. Schema 1 and 2 recipes are unchanged. Snapshots keep the recipe's
own schema instead of always using schema 2, so `restore` reproduces `state`.
A wrapper without schema 3 support rejects the recipe at `add` with
"unsupported schema" rather than ignoring the field.

### D8. Fixtures and profile

- The reference profile and `agent/launcher.sh` drop `.config/openspec`.
- The fixture profiles keep a shared directory, so shared tests still cover
  `shared_dirs`, but under a neutral name: `.config/fixture-shared`.
- `agent/policies/default.json` describes Node as the base image runtime
  without naming OpenSpec.

## Risks / Trade-offs

- **An older wrapper sharing the library meets a schema 3 entry.** Its
  `launch-env` may reject the whole library or ignore `state`.
  → Implementation verifies the current behavior with a schema 3 manifest
  against the `hull-ref-*` code. If an older wrapper would fail, the index
  keeps the field out of the parts older code reads. The finding is recorded
  in `docs/validation.md`.
  → Finding (`hull-ref-12`): `launch-env`, `list` and `remove` read such a
  library, and `add` refuses a schema 3 recipe by name. But an older
  wrapper's `add`, `remove` or `verify` regenerates `index.json` without
  `state`, while it keeps every manifest key. So `launch-env` reads state
  from the manifests and the index carries no `state`. An older wrapper's
  `restore` refuses the whole snapshot directory while it holds a schema 3
  snapshot; the operator accepted documenting this for the mixed-version
  period (`docs/propagation.md`).
- **Amber still declares `.config/openspec` when the toolchain arrives.**
  Amber sessions stop with a conflict. → The adoption that brings the shared
  code also removes the entry from amber's profile, and the propagation
  checklist states it. The launch error names the cause in any case.
- **A recipe makes a sensitive path writable and persistent.** → The
  allowlisted prefixes and the reserved paths apply, state is per toolchain,
  the operator alone runs `add`, and `add` prints the declared state paths.
- **Operators lose OpenSpec when images rebuild.** → Breaking-change notes in
  the CHANGELOG and README point to the `openspec-toolchain` kit.
  `toolchains.md` lists the kit.
- **Each architecture's recipe is 117 MB larger (D2).** → Accepted by the
  operator in exchange for independence from the base image.
- **Toolchains added during a session get no state mounts.** → Documented,
  in the same way as `PATH`, which also updates only in new sessions.

## Migration Plan

1. Implement and verify this change in hull-core, then tag `hull-ref-N`.
2. Create the `openspec-toolchain` kit and verify its recipes with
   `--hull-toolchain check` (separate change).
3. Adopt `hull-ref-N` in each wrapper. The adoption removes OpenSpec from the
   `Containerfile` and image tests, and in amber removes `.config/openspec`
   from `shared_dirs`.
4. Operators rebuild images under maintenance, then register the OpenSpec
   toolchain if they use it.

Rollback: reinstall the previous release. Toolchain state stays on disk and
is not read by older releases.

## Open Questions

- The wrappers still differ from one another in ways that need checking in a
  future change. For example, persistent shared directories differ between
  products. That change will also decide whether the family table can become
  the single source for those paths.
