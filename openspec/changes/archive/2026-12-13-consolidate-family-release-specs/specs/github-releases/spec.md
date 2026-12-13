## ADDED Requirements

### Requirement: Repository release hygiene
For every product release, each Hull repository SHALL provide:
- a Keep-a-Changelog `CHANGELOG.md` section for the released version;
- the uniform MIT copyright holder `Yari Latini Corazzini` in `LICENSE`;
- the family parity table in `docs/network-contract.md`, identical across the repositories;
- concise GitHub Release download guidance in the rendered `README.md`.

#### Scenario: Repository is ready for a product release
- **WHEN** a Hull repository is prepared for the product release `X.Y.Z`
- **THEN** it passes `tools/legacy-names.py`, `tools/render_docs.py --check`, the license and changelog consistency checks and the parity table alignment

#### Scenario: A product joins the family
- **WHEN** a product is prepared for its first public release
- **THEN** it meets the same hygiene as every other Hull repository
- **AND** the parity tables of all repositories list it

## REMOVED Requirements

### Requirement: Coordinated v1.0.0 repository hygiene
**Reason**: It described one release of six repositories. The family now has seven, and the same rules apply to every product release.
**Migration**: Use "Repository release hygiene", which applies the same checks to every Hull repository and every product release.
