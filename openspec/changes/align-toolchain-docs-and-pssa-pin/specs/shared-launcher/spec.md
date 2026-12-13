## ADDED Requirements

### Requirement: Analyzer pin follows the powershell toolchain kit
The pinned PSScriptAnalyzer version SHALL be one value. It SHALL be the same in the reference check, its fallback image and the shared CI workflows of the Hull repositories and of the toolchain kits. It SHALL equal the analyzer version that the `powershell` toolchain kit ships. A host unit test SHALL enforce both rules. It SHALL compare with the kit only when the sibling kit checkout is present, so CI needs no sibling checkout.

#### Scenario: Pins agree with the kit
- **WHEN** the reference check, its fallback, both shared CI workflows and the `powershell` toolchain kit name the same PSScriptAnalyzer version
- **THEN** the host unit test passes
- **AND** the reference check run in a session with that kit's image registered imports the pinned analyzer and checks the files

#### Scenario: Kit ships a different analyzer
- **WHEN** the sibling `powershell-toolchain` checkout ships a PSScriptAnalyzer version other than the reference pin
- **THEN** the host unit test fails and names both versions and the kit file it read

#### Scenario: Pins disagree inside the reference
- **WHEN** the reference check, its fallback or a shared CI workflow names a different PSScriptAnalyzer version or package hash than the others
- **THEN** the host unit test fails and names the file that differs, whether or not the kit checkout is present

#### Scenario: Kit checkout absent
- **WHEN** the host unit test runs without a sibling `powershell-toolchain` checkout, as in CI
- **THEN** the comparison with the kit is skipped with a reason that names the missing checkout
- **AND** the consistency check inside the reference still runs
