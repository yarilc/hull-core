## ADDED Requirements

### Requirement: Agent session settings win over toolchain variables
The launcher core SHALL apply the agent part's fixed session settings after toolchain and forwarded variables, so those settings keep their values. A toolchain recipe SHALL NOT override them.

#### Scenario: Toolchain sets an agent setting
- **WHEN** a toolchain sets a variable the agent part fixes
- **THEN** the session keeps the agent part's value

## MODIFIED Requirements

### Requirement: Analyzer pin follows the powershell toolchain kit
The pinned PSScriptAnalyzer version SHALL be one value. It SHALL be the same in the repository check, its fallback image and the shared CI workflows of the Hull repositories and of the toolchain kits. It SHALL equal the analyzer version that the `powershell` toolchain kit ships. A host unit test SHALL enforce both rules. It SHALL compare with the kit only when the sibling kit checkout is present, so CI needs no sibling checkout.

#### Scenario: Pins agree with the kit
- **WHEN** the repository check, its fallback, both shared CI workflows and the `powershell` toolchain kit name the same PSScriptAnalyzer version
- **THEN** the host unit test passes
- **AND** the repository check run in a session with that kit's image registered imports the pinned analyzer and checks the files

#### Scenario: Kit ships a different analyzer
- **WHEN** the sibling `powershell-toolchain` checkout ships a PSScriptAnalyzer version other than the shared pin
- **THEN** the host unit test fails and names both versions and the kit file it read

#### Scenario: Pins disagree inside a repository
- **WHEN** the repository check, its fallback or a shared CI workflow names a different PSScriptAnalyzer version or package hash than the others
- **THEN** the host unit test fails and names the file that differs, whether or not the kit checkout is present

#### Scenario: Kit checkout absent
- **WHEN** the host unit test runs without a sibling `powershell-toolchain` checkout, as in CI
- **THEN** the comparison with the kit is skipped with a reason that names the missing checkout
- **AND** the consistency check inside the repository still runs

### Requirement: Common launcher interface
Every wrapper SHALL accept the same `--hull-*` options and `<P>_*` variables (including `<P>_AGENTS_DIR=1` for read-only `/hull-home/.agents`) and SHALL export `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`. Default networking SHALL be `provider` with auth methods or `offline` otherwise, shell-command profiles always run in shell mode, and agent-specific variables appear after common ones in `--hull-help`.

#### Scenario: Agent profile without a mode
- **WHEN** a wrapper whose profile has authentication methods starts without `<P>_NETWORK` and without provider settings
- **THEN** it selects `provider`, stops with setup guidance, and performs no engine or state operation

#### Scenario: Shell-command profile
- **WHEN** a wrapper whose profile command is a shell starts with or without `--hull-shell`
- **THEN** it runs `/bin/bash` with the arguments in both cases

#### Scenario: Common storage environment variables and global skills opt-in
- **WHEN** any wrapper starts a session or prints `--hull-help`
- **THEN** the session exports `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`
- **AND** `--hull-help` lists `<P>_AGENTS_DIR=1` in the common variables section

### Requirement: Harness metadata in the agent profile

The agent profile SHALL accept an optional `harness` object with the harness's full product `name` and its `vendor`. A profile that declares authentication methods SHALL declare it. Only documentation rendering SHALL read it.

#### Scenario: Wrapper profile without harness metadata

- **WHEN** a profile declares authentication methods and no `harness` object
- **THEN** profile validation fails naming the field

#### Scenario: Profile without authentication methods

- **WHEN** a profile declares no authentication methods and no `harness` object
- **THEN** it validates, and its rendered documentation carries no non-affiliation notice

### Requirement: PowerShell files pass PSScriptAnalyzer and logic tests
The shim and Windows entry SHALL pass PSScriptAnalyzer at warning level with a pinned analyzer version, and shim logic tests SHALL pass on PowerShell 7. The repository check SHALL run both without network on any checkout, selecting `HULL_POWERSHELL_IMAGE`, then a registered `powershell` toolchain image (`--pull=never`), then the `tools/powershell.Containerfile` fallback, enforcing `-RequiredVersion` for the pinned analyzer. Windows PowerShell 5.1 SHALL be validated on Windows and logged.

#### Scenario: New analyzer finding
- **WHEN** a change to the shim introduces a PSScriptAnalyzer warning
- **THEN** the repository check fails naming the file and line

#### Scenario: Shim logic regression
- **WHEN** a change breaks argument encoding, environment selection or a refusal rule
- **THEN** the shim logic tests fail without a Windows host

#### Scenario: Offline session with registered powershell toolchain
- **WHEN** the repository check runs in an offline session whose `/toolchains/index.json` registers a `powershell` image present in the session container engine
- **THEN** the check uses that image with `--pull=never --network=none`, verifies the exact pinned `PSScriptAnalyzer` version, and runs without network access or building `tools/powershell.Containerfile`

#### Scenario: Explicit HULL_POWERSHELL_IMAGE override missing locally
- **WHEN** `HULL_POWERSHELL_IMAGE` names an image that does not exist in `podman`
- **THEN** the repository check exits non-zero before attempting any network download or image build

#### Scenario: Toolchain image carries wrong PSScriptAnalyzer version
- **WHEN** the selected PowerShell image does not contain the exact pinned `PSScriptAnalyzer` version
- **THEN** `Import-Module PSScriptAnalyzer -RequiredVersion <pinned>` fails closed and the repository check exits non-zero

#### Scenario: Windows PowerShell 5.1 validation
- **WHEN** a release tag changes the shim, the bootstrap or the Windows entry
- **THEN** the validation log records the Windows host check of that tag on Windows PowerShell 5.1
