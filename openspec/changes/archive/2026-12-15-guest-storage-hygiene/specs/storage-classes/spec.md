# Spec Delta

## ADDED Requirements

### Requirement: Launcher-only guest cache metadata outside container mounts
When `<P>_READONLY_STATE` is disabled, the launcher SHALL record two private (`0600`), non-secret host metadata files using pure Bash/coreutils strictly outside every container mount: `hull/projects/<project-hash>/.project` (last-used UTC epoch seconds and canonical project path) and `hull/scratch/session.<token>/cache-ref` (active `<project-hash>` and `<state-scope>`). Under `<P>_READONLY_STATE=1`, neither file SHALL be created or updated. Existing caches lacking `.project` SHALL remain valid.

#### Scenario: Writable session records project breadcrumb and active cache reference outside container mounts
- **WHEN** a session launches in project A with `<P>_READONLY_STATE` disabled
- **THEN** the launcher atomically writes `0600` metadata to `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects/<project-hash>/.project` (containing the UTC epoch timestamp and canonical project path) and `${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch/session.<token>/cache-ref` (containing `<project-hash>` and `<state-scope>`)
- **AND** neither file is mounted into or visible inside the agent container, proxy container, or session engine

#### Scenario: Read-only state mode creates no project metadata or persistent cache reference
- **WHEN** a session launches with `<P>_READONLY_STATE=1`
- **THEN** the launcher does not create or update `hull/projects/<project-hash>/.project` and does not write a persistent `cache-ref` entry in the session scratch directory

#### Scenario: Pure Bash/coreutils launch still records metadata without Python
- **WHEN** an unrestricted session with `<P>_TOOLCHAINS=0` launches on a host without Python 3
- **THEN** `launcher/core.sh` still writes `.project` and `cache-ref` atomically using only Bash and GNU coreutils
