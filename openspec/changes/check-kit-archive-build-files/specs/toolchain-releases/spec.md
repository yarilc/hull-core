## ADDED Requirements

### Requirement: Archive holds the build script inputs
The kit packager SHALL refuse a payload that leaves out a tracked file which the kit's `build.sh` or `build.ps1` references, and SHALL name that file. CI and the release workflow SHALL fail on that refusal before anything is published.

#### Scenario: Excluded file referenced by its path
- **WHEN** `build.sh` or `build.ps1` contains the path of a tracked file, with `/` or `\` separators, that the default exclusions or `release.json` leave out
- **THEN** packaging fails and names the file

#### Scenario: Excluded file referenced by directory and name
- **WHEN** a build script names the file's last directory component and its file name as quoted strings, as in `Join-Path 'tools' 'bundle.py'`
- **THEN** packaging fails and names the file

#### Scenario: Included file
- **WHEN** `release.json` keeps the referenced file with `include`
- **THEN** packaging succeeds and the archives contain it
