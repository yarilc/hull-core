# container-setup Spec Delta

## MODIFIED Requirements

### Requirement: Protected complete installation
Setup SHALL prepare all release files (including `launcher/core.sh` and `agent/launcher.sh`) on native storage outside writable mounts, validating ownership and overlaps without recursive repair or relabeling. With `<host_root>` active, workspaces stay outside `<host_root>`, while writable state mounts stay inside `<host_root>/<wrapper>/` or `<host_root>/shared/<dir>` excluding `machine.json`, `preferences.json`, `shared/{mirrors,toolchains,acl,.agents}`, and siblings. Setup ignores host `ENV_VARS`/`READONLY_STATE`.

#### Scenario: Checkout on a Windows mount
- **WHEN** setup runs from a checkout on a permission-emulating Windows filesystem and the user selects a valid native installation
- **THEN** it copies the required installation inputs to native storage and validates them there
- **AND** it does not require executing a compiled guard on the source mount

#### Scenario: Unsafe installation or state path
- **WHEN** a chosen path has unsafe ancestors, cannot enforce private permissions (and is not under a Windows host-NTFS-ACL-verified sandbox root on `drvfs`), or overlaps an application-writable mount
- **THEN** setup identifies the path and fails without modifying existing permissions or claiming completion

#### Scenario: Host sandbox control and sibling paths stay isolated from state mounts
- **WHEN** setup or a managed launch with `<host_root>` active selects a writable state directory that equals `<host_root>`, `<host_root>/<wrapper>`, or `<host_root>/shared`, or overlaps `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, `shared/acl/`, `shared/.agents`, or another wrapper's subtree
- **THEN** validation fails before image preparation or container launch naming the conflicting path

#### Scenario: Installed launcher core
- **WHEN** setup completes an installation
- **THEN** the release contains `launcher/core.sh` and `agent/launcher.sh` as protected files, and a managed launch refuses a release where either is writable by others

### Requirement: Setup labels wrapper-owned directories on SELinux hosts
When the verified engine reports SELinux enabled, guided setup SHALL list and (on basic apply or explicit advanced consent) label with `container_file_t:s0` any wrapper state directories, toolchain library, existing toolchain state directories, and existing guest project cache root (`~/.cache/hull/projects`) lacking a container-accessible label, reporting each change. Setup SHALL label its disposable smoke workspace and SHALL never label operator workspaces.

#### Scenario: Fresh setup on an SELinux host
- **WHEN** the engine reports SELinux enabled and the state directories and toolchain library are in a home where confined containers cannot write or map files
- **THEN** the setup plan lists those directories for container labeling
- **AND** during apply setup labels them before the smoke check, the smoke session can write its configuration directory, and the preparation effects list each labeled directory

#### Scenario: Existing toolchain state and guest project cache labeled on SELinux
- **WHEN** the engine reports SELinux enabled and existing toolchain state directories or `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` exist without a container-accessible label
- **THEN** the setup plan lists those directories for shared container labeling
- **AND** during apply setup gives them `container_file_t:s0` and reports each labeled directory in the preparation effects

#### Scenario: Directories already usable by containers
- **WHEN** a state directory, toolchain library, toolchain state directory, or guest project cache root already has the shared container label or lies on a filesystem mounted with a fixed context
- **THEN** setup neither lists nor relabels it

#### Scenario: Engine without SELinux
- **WHEN** the engine reports SELinux disabled
- **THEN** the plan lists no labeling and setup changes no label

#### Scenario: Operator workspaces
- **WHEN** setup prepares an installation
- **THEN** no operator workspace or project directory is listed or labeled
