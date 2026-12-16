# Spec Delta

## MODIFIED Requirements

### Requirement: Legacy-name check

Each repository SHALL have a check that fails when one of its current-state files names an old product, prefix, option, path or tag. History stays out of the check: commits, archived and active OpenSpec changes, the workspace history, dated validation records, released changelog entries and the parity table, whose adoption cells name each repository's current pin. An old name cited on purpose SHALL pass only on the lines that the check lists as citations of that name.

#### Scenario: Old name reintroduced

- **WHEN** a change adds `SANDBOX_CONTAINER_NETWORK` or `sandbox-ref-` to a current-state file
- **THEN** the repository's legacy-name check fails and names the file and line

#### Scenario: Naming spec cites the old names

- **WHEN** the check scans hull-core's `product-naming` spec, whose scenarios name old variables, images, options and tags to say that they have no effect or remain as history
- **THEN** the check passes on those cited lines
- **AND** the same old name added to another line of the spec makes the check fail on that line

#### Scenario: Workspace history keeps the old names
- **WHEN** the check scans `hull-core`, whose `openspec/workspace-history/` holds the archived `rename-to-hull` change that names the old products on purpose
- **THEN** the check passes on every file under `openspec/workspace-history/`
- **AND** the same old name added to a current-state file still makes the check fail
