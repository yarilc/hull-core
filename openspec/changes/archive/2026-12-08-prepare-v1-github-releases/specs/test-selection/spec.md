# Spec Delta

## ADDED Requirements

### Requirement: Test area map covers release and CI files
`tools/test-areas.json` SHALL map `.github/`, `VERSION`, `CHANGELOG.md`, and the release packaging test module so `tests/test_areas.py` passes with full coverage of all tracked files.

#### Scenario: Tracked CI and release files are mapped in test-areas.json
- **WHEN** `tests/test_areas.py` runs after adding `.github/`, `VERSION`, `CHANGELOG.md`, and `tests/test_release_packaging.py`
- **THEN** every tracked file matches a defined area or ignore rule and `tests/test_areas.py` exits 0
