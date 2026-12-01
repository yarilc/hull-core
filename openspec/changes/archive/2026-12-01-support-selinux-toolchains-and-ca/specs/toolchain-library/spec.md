# Spec Delta

## ADDED Requirements

### Requirement: Toolchain commands respect SELinux labels
On engines with SELinux enabled, `--container-toolchain add` SHALL give a newly created library directory the shared container label (`container_file_t:s0`) while empty and remove it if labeling fails. When an existing library lacks a container-accessible label, `add` and `verify` SHALL stop before any fetch or container operation without relabeling it, giving setup and `chcon` guidance. `list`, `remove` and `verify` SHALL NOT create a missing library directory.

#### Scenario: New library created by add on an SELinux engine
- **WHEN** the engine reports SELinux enabled and `--container-toolchain add` targets a library directory that does not exist yet
- **THEN** `add` creates the private directory, gives the empty directory the shared container label before writing or extracting files, and proceeds with installation and verification
- **AND** if labeling fails, `add` removes the empty directory and exits non-zero with the `chcon` error before any fetch or container call

#### Scenario: Existing unlabeled library refused by add and verify
- **WHEN** the engine reports SELinux enabled and an existing toolchain library has neither the shared container label nor a fixed filesystem context
- **THEN** `add` and `verify` exit non-zero before any image pull, download or container check, name the library path, and direct the operator to rerun setup or run `chcon -R -t container_file_t -l s0`
- **AND** neither command relabels or modifies the existing directory

#### Scenario: Existing labeled or fixed-context library accepted
- **WHEN** the engine reports SELinux enabled and the existing toolchain library already has `container_file_t` at `s0` or lies on a filesystem mounted with a fixed `context=` option
- **THEN** `add` and `verify` apply no label change and proceed as normal

#### Scenario: Read-only and removal commands do not create a missing library
- **WHEN** the toolchain library directory does not exist and the operator runs `--container-toolchain list`, `remove <name>`, or `verify`
- **THEN** none of those commands creates the directory
- **AND** `list` reports no installed toolchains without querying the engine, `remove` fails naming the missing toolchain, and `verify` reports no installed toolchain to verify (or fails naming the missing toolchain)

#### Scenario: Engine without SELinux skips library labeling
- **WHEN** the engine reports SELinux disabled
- **THEN** `add` and `verify` query or change no SELinux labels and behave as before
