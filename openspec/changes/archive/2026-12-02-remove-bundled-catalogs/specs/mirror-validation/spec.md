# Spec Delta

## MODIFIED Requirements

### Requirement: Static build-context preflight
Before launching sessions, both validators SHALL inspect the target checkout and fail a dedicated preflight case if `Containerfile` or `.containerignore` omits `network/revisions.py`, or if `network/.containerignore` omits any `mirror*.py` module copied by `network/Containerfile`. Preflight SHALL NOT require bundled `setup/mirror-catalog/` files.

#### Scenario: Missing revisions entry in a wrapper checkout
- **WHEN** a wrapper checkout adopts `sandbox-ref-37` shared files without adding `network/revisions.py` to its `Containerfile` or `.containerignore`
- **THEN** the build-context preflight case reports `RESULT FAIL` naming the missing entry

#### Scenario: Checkout without bundled mirror catalog passes preflight
- **WHEN** a validator runs against a checkout whose `setup/mirror-catalog/` directory has been removed and whose `Containerfile`, `.containerignore`, and `network/.containerignore` are aligned
- **THEN** the build-context preflight case reports `RESULT PASS`

### Requirement: Host mirror library CLI validation without operator side effects
`tools/mirror-validate.sh` SHALL run `--container-mirror add`, `list`, `verify`, and `remove` on host Python with an isolated private `0700` `XDG_DATA_HOME` library and temporary workspace, leaving `~/.local/share/sandbox-mirrors` unchanged. It SHALL generate temporary RPM and multi-ecosystem profile files outside writable mounts, verifying installation, live probing, and refusal of unsafe `/tmp` paths.

#### Scenario: Isolated library on Rocky Linux 9 host Python 3.9
- **WHEN** `tools/mirror-validate.sh` runs on native Rocky Linux 9 with host Python 3.9
- **THEN** `--container-mirror add` for generated temporary Rocky 9 and AL2023 profile files, `list`, `verify`, `/tmp` refusal, and custom multi-ecosystem profile `add`/`verify`/`remove` execute against the isolated `XDG_DATA_HOME` library and leave `~/.local/share/sandbox-mirrors` untouched

#### Scenario: Podman Machine automatic namespace entry
- **WHEN** `tools/mirror-validate.sh` runs inside a Podman Machine WSL distribution outside the machine's `systemd` namespaces
- **THEN** it re-executes itself inside the machine's namespaces through `launcher/windows/enter.sh` before running Podman or wrapper commands

### Requirement: Windows entry and Windows-drive profile validation
`tools/mirror-validate.ps1` SHALL run on PowerShell 5.1 and 7 with ASCII-only LF source, invoking `<checkout>\<name>.ps1`. It SHALL generate temporary validation-named RPM and multi-ecosystem profiles on a Windows drive outside writable mounts, verifying drive-path import, overlap refusals, and cleanup of only its own validation profiles and temporary folders without disturbing operator profiles.

#### Scenario: Windows-drive profile import and boundary refusals
- **WHEN** `tools/mirror-validate.ps1` runs against a mirror-capable installation on Windows with Podman Machine
- **THEN** adding generated temporary RPM and custom multi-ecosystem profiles from a Windows drive outside writable mounts succeeds and verifies live, overlapping paths inside the workspace, widened worktree, or entry directory are refused, and previously installed operator profiles (including any operator-installed `rocky9` or `al2023` profile) remain intact after cleanup
