# Spec Delta

## ADDED Requirements

### Requirement: Installation manifest preserves VERSION
`setup/common.py` SHALL include `VERSION` in `MANIFEST` so Linux, macOS, and Windows protected installations copy `VERSION` into the active release directory and support `--hull-version` from the installed command.

#### Scenario: Protected installation includes VERSION
- **WHEN** setup or Windows `--hull-install` copies the manifest files into a protected release or per-user installation
- **THEN** `VERSION` is copied alongside the launcher scripts and `<name> --hull-version` succeeds from the installed command
