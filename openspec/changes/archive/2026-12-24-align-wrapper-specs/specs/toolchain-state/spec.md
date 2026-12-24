## MODIFIED Requirements

### Requirement: Declared state avoids reserved paths
A declared state path SHALL NOT equal, contain, or lie inside `.config/hull-*`, `.agents`, `.cache`, `.npm`, the running wrapper's config, shared, `cache_dirs`, `scratch_dirs`, or `agent_mounts` home paths, any path in the family reserved-path table (including `cache_dirs` and `scratch_dirs`), or another installed toolchain's state path.

#### Scenario: Wrapper configuration directory
- **WHEN** a recipe declares `.config/hull-<product>/cache`
- **THEN** validation fails naming `.config/hull-*` as the reserved owner

#### Scenario: Reserved global skills path
- **WHEN** a recipe declares `.agents` or `.agents/skills` in `state`
- **THEN** validation fails naming `.agents` as reserved

#### Scenario: Another product's shared directory
- **WHEN** a recipe declares `.local/share/example-app` and the family table lists it as a sibling product's shared directory
- **THEN** validation fails naming the owning product and that directory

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
- **WHEN** `check` runs on a recipe that declares `.local/share/example-app`
- **THEN** it exits non-zero naming the owning product, even when run from another wrapper

#### Scenario: Nothing fetched
- **WHEN** `check` runs on a recipe with an unreachable archive URL
- **THEN** no network request is made, no library or lock is created, no container starts, and only the recipe content is judged

### Requirement: Family reserved-path table
The shared code SHALL list every family product's configuration directory, shared directories, `cache_dirs`, `scratch_dirs`, and possible `agent_mounts` destinations, including products that declare such paths. A reference test SHALL compare the table with every present sibling and fail on a difference, an unlisted sibling, or a stale adoption-pending entry.

#### Scenario: Wrapper adds a shared directory
- **WHEN** a sibling wrapper's profile gains a shared directory that the table does not list
- **THEN** the reference test fails, naming the product and the path

#### Scenario: Wrapper adds a cache or scratch directory
- **WHEN** a sibling wrapper's profile gains a `cache_dirs` or `scratch_dirs` entry that the table does not list
- **THEN** the reference test fails, naming the product and the path

#### Scenario: A sibling product's paths are reserved
- **WHEN** a schema 3 recipe from any wrapper declares a state path overlapping one of a sibling product's configuration, shared, cache, or mount paths
- **THEN** the recipe check fails naming the product and that path

#### Scenario: Unlisted sibling
- **WHEN** a Hull sibling with a valid profile is present beside the reference but absent from the table
- **THEN** the reference test fails naming that sibling and the table

#### Scenario: A product moves off the bundled OpenSpec release
- **WHEN** a product's manifest no longer pins the release that bundled OpenSpec and its checkout still declares `.config/openspec`
- **THEN** the reference test fails, naming the product and the path, because no adoption-pending entry covers it

#### Scenario: Sibling products transition off an earlier tag onto four-class storage paths
- **WHEN** a sibling product pins a tag after the recorded adoption tag and its checkout still declares a path that the table does not list for it
- **THEN** the reference test fails, naming the product and the path, because no adoption-pending entry covers it

#### Scenario: Adoption-pending entry follows the product's pin
- **WHEN** an adoption-pending entry names a product, a path kind, a path and a reference tag, and the product's checkout differs from the table only by that path
- **THEN** the reference test passes while the product's manifest pins that tag
- **AND** once the manifest pins another tag, the same difference fails the test, naming the product and the path

#### Scenario: Sibling checkout absent
- **WHEN** the reference test runs without a sibling checkout
- **THEN** it skips that product with a message and still checks the others
