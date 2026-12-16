# Spec Delta

## MODIFIED Requirements

### Requirement: Guidelines reach every agent
Each of the seven repositories (`hull-core`, `hull-amber`, `hull-jade`, `hull-slate`, `hull-quartz`, `hull-cobalt`, `hull-opal`) SHALL state this rule in `AGENTS.md`, in a section named "Change workflow and validation environments", whose text SHALL be the same in all seven. Each SHALL have a `CLAUDE.md` that holds only the import `@AGENTS.md`.

#### Scenario: Claude session in a repository
- **WHEN** a Claude session works in one of the seven repositories
- **THEN** it loads that repository's `AGENTS.md` through `CLAUDE.md`

#### Scenario: Guidelines edited
- **WHEN** a maintainer changes a repository's guidelines
- **THEN** only `AGENTS.md` changes, and `CLAUDE.md` still holds only `@AGENTS.md`

#### Scenario: No conflicting guideline
- **WHEN** a maintainer reads `AGENTS.md` in any of the seven repositories
- **THEN** no line asks for another environment within a change, and the Windows PowerShell 5.1 check, sessions opened on other hosts and operator checks with real accounts are named as follow-up after closure

#### Scenario: Same section in every repository
- **WHEN** the section's text changes in one repository
- **THEN** the same change makes the same edit in the other six, and the seven section bodies have one SHA-256
