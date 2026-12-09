# toolchain-state Delta

## MODIFIED Requirements

### Requirement: Family reserved-path table
The shared code SHALL list every family product's configuration directory, shared directories and possible `agent_mounts` destinations, including `hull-opal` with its ACLI shared directories and optional skill mount. A reference test SHALL compare the table with every present sibling and SHALL fail on a difference, an unlisted sibling, or an adoption-pending entry whose owning sibling no longer pins the release that created the overlap.

#### Scenario: Wrapper adds a shared directory
- **WHEN** a sibling wrapper's profile gains a shared directory that the table does not list
- **THEN** the reference test fails, naming the product and the path

#### Scenario: Rovo Dev paths are reserved
- **WHEN** a schema 3 recipe from any wrapper declares a state path overlapping one of Rovo Dev's configuration, shared or mount paths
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
