# toolchain-state Spec Delta

## MODIFIED Requirements

### Requirement: Recipes declare state paths
A schema 3 recipe SHALL be able to declare `state`: 1 to 16 distinct normalized home-relative directory paths strictly below `.config/`, `.local/share/`, or `.local/state/`, with no empty, `.`, or `..` segments, no leading `/`, and no colon, CR, LF, or NUL. Paths below `.cache/` SHALL be rejected with guidance to use `HULL_CACHE_DIR` (`/hull-cache`). Schema 1/2 and image-only recipes SHALL NOT declare `state`.

#### Scenario: Valid declaration
- **WHEN** a schema 3 recipe declares `state` as `.config/openspec`, `.local/share/openspec` and `.local/state/openspec`
- **THEN** validation accepts it

#### Scenario: Cache path rejected from persistent toolchain state
- **WHEN** a schema 3 recipe declares `.cache/tool` in `state`
- **THEN** validation fails naming `.cache/tool`, stating that `.cache/` is excluded from host persistent `state`, and directing caches to `HULL_CACHE_DIR` (`/hull-cache`)

#### Scenario: Path outside the allowed prefixes
- **WHEN** a recipe declares `.ssh/keys`, `.gitconfig`, `.config` or `/hull-home/.config/x`
- **THEN** validation fails naming the path and the allowed prefixes, before fetching anything

#### Scenario: Unsafe path shape
- **WHEN** a recipe declares `.config/a/../b`, `.config//b` or a path containing a colon
- **THEN** validation fails naming the path

#### Scenario: State in an older schema
- **WHEN** a schema 2 recipe declares `state`
- **THEN** validation fails, stating that `state` requires schema 3

### Requirement: Declared state avoids reserved paths
A declared state path SHALL NOT equal, contain, or lie inside `.config/hull-*`, `.agents`, `.cache`, `.npm`, the running wrapper's config, shared, `cache_dirs`, `scratch_dirs`, or `agent_mounts` home paths, any path in the family reserved-path table (including `cache_dirs` and `scratch_dirs`), or another installed toolchain's state path.

#### Scenario: Wrapper configuration directory
- **WHEN** a recipe declares `.config/hull-core/cache`
- **THEN** validation fails naming `.config/hull-*` as the reserved owner

#### Scenario: Reserved global skills path
- **WHEN** a recipe declares `.agents` or `.agents/skills` in `state`
- **THEN** validation fails naming `.agents` as reserved

#### Scenario: Another product's shared directory
- **WHEN** a recipe declares `.local/share/opencode` and the family table lists it as a hull-slate shared directory
- **THEN** validation fails naming hull-slate and that directory

#### Scenario: Another product's cache or scratch directory
- **WHEN** a recipe declares a path listed in a family product's `cache_dirs` or `scratch_dirs`
- **THEN** validation fails naming the owning product and that directory

#### Scenario: Overlap with another toolchain
- **WHEN** toolchain `a` is installed with state `.config/tool` and a recipe for `b` declares `.config/tool/sub`
- **THEN** `add` fails naming `a`, its path and the declared path, and the library is unchanged

#### Scenario: Replacing the same toolchain
- **WHEN** a new version of toolchain `a` declares the same state paths as the installed `a`
- **THEN** the paths are not treated as a conflict

### Requirement: Recipes can be checked before publication
`--hull-toolchain check <recipe.json>` SHALL validate a recipe on the host without fetching sources, writing the library or starting a container. It SHALL apply the schema rules, the state path rules and the family reserved-path table, and when a library exists, it SHALL also check against the installed toolchains. It SHALL print every problem found and SHALL exit non-zero if there is any.

#### Scenario: Clean recipe
- **WHEN** a kit runs `check` on a valid schema 3 recipe whose state avoids every reserved path
- **THEN** the command exits 0 and prints the declared state paths

#### Scenario: Recipe that conflicts with one product
- **WHEN** `check` runs on a recipe that declares `.local/share/opencode`
- **THEN** it exits non-zero, naming hull-slate as the owner, even when run from another wrapper

#### Scenario: Nothing fetched
- **WHEN** `check` runs on a recipe with an unreachable archive URL
- **THEN** no network request is made, no library or lock is created, no container starts, and only the recipe content is judged

### Requirement: Family reserved-path table
The shared code SHALL list every family product's configuration directory, shared directories, `cache_dirs`, `scratch_dirs`, and possible `agent_mounts` destinations, including `hull-opal` and `hull-slate`. A reference test SHALL compare the table with every present sibling and fail on a difference, an unlisted sibling, or a stale adoption-pending entry.

#### Scenario: Wrapper adds a shared directory
- **WHEN** a sibling wrapper's profile gains a shared directory that the table does not list
- **THEN** the reference test fails, naming the product and the path

#### Scenario: Wrapper adds a cache or scratch directory
- **WHEN** a sibling wrapper's profile gains a `cache_dirs` or `scratch_dirs` entry that the table does not list
- **THEN** the reference test fails, naming the product and the path

#### Scenario: Rovo Dev paths are reserved
- **WHEN** a schema 3 recipe from any wrapper declares a state path overlapping one of Rovo Dev's configuration, shared, cache, or mount paths
- **THEN** the recipe check fails naming Rovo Dev and that path

#### Scenario: Unlisted sibling
- **WHEN** a Hull sibling with a valid profile is present beside the reference but absent from the table
- **THEN** the reference test fails naming that sibling and the table

#### Scenario: Amber moves off the bundled OpenSpec release
- **WHEN** Amber's manifest no longer pins the release that bundled OpenSpec
- **THEN** the legacy exception for `.config/openspec` no longer suppresses the table difference and is no longer treated as pending

#### Scenario: Sibling checkout absent
- **WHEN** the reference test runs without a sibling checkout
- **THEN** it skips that product with a message and still checks the others
