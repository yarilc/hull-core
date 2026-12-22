# Spec Delta

## MODIFIED Requirements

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
- **WHEN** Amber's manifest no longer pins the release that bundled OpenSpec and Amber's checkout still declares `.config/openspec`
- **THEN** the reference test fails, naming Amber and the path, because no adoption-pending entry covers it

#### Scenario: Siblings transition off hull-ref-17 onto four-class storage paths
- **WHEN** `hull-opal`, `hull-quartz` or `hull-slate` pins a tag after `hull-ref-17` and its checkout still declares a path that the table does not list for it
- **THEN** the reference test fails, naming the product and the path, because no adoption-pending entry covers it

#### Scenario: Adoption-pending entry follows the product's pin
- **WHEN** an adoption-pending entry names a product, a path kind, a path and a reference tag, and the product's checkout differs from the table only by that path
- **THEN** the reference test passes while the product's manifest pins that tag
- **AND** once the manifest pins another tag, the same difference fails the test, naming the product and the path

#### Scenario: Sibling checkout absent
- **WHEN** the reference test runs without a sibling checkout
- **THEN** it skips that product with a message and still checks the others
