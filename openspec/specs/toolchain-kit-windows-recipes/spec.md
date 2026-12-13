# toolchain-kit-windows-recipes Specification

## Purpose

Ensure that recipes built by a toolchain kit on a Windows host are accepted by Hull through WSL, which refuses group- or world-writable recipes, by publishing them with the Windows read-only attribute.

## Requirements

### Requirement: Windows recipes are published read-only
Every toolchain kit whose `build.ps1` publishes a toolchain recipe on Windows SHALL leave that recipe with the Windows read-only attribute before it reports success, so that `--hull-toolchain add` accepts the recipe under default DrvFS permissions without manual changes. This applies whether the recipe is written natively by `build.ps1` or by `build.sh` inside the Podman machine.

#### Scenario: First build
- **WHEN** an operator runs `.\build.ps1` on Windows and no recipe exists
- **THEN** the build succeeds and the published recipe has the read-only attribute
- **AND** the printed `--hull-toolchain add` command registers it without a permission error

#### Scenario: Rebuild over a read-only recipe
- **WHEN** the operator reruns `.\build.ps1` and the recipe from an earlier build is read-only
- **THEN** the build replaces the recipe and the new recipe has the read-only attribute

#### Scenario: Failed rebuild
- **WHEN** the build cannot replace an existing read-only recipe, or the machine build fails
- **THEN** the build exits nonzero, prints no registration command, and the existing recipe keeps its read-only attribute

#### Scenario: Attribute cannot be set
- **WHEN** the build cannot set the read-only attribute on the published recipe
- **THEN** the build exits nonzero with a diagnostic that names the recipe and prints no registration command
