# storage-classes Spec Delta

## ADDED Requirements

### Requirement: Trusted cross-session mirror cache on native guest storage
For mirror- and provider-mode sessions outside qualification probes, the launcher SHALL back the egress proxy cache at `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` (private `0700`, symlink-free, native Linux guest storage outside host shares and writable mounts), mounted exclusively in the proxy container at `/cache` (`nosuid,nodev,noexec`) and never in the agent or session engine. Under `<P>_READONLY_STATE=1`, it SHALL never create it and SHALL mount an existing valid cache read-only.

#### Scenario: Proxy-only trusted cache is invisible to agent and session engine
- **WHEN** a mirror- or provider-mode session starts with the trusted mirror cache active
- **THEN** `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` is bind-mounted at `/cache:rw,nosuid,nodev,noexec` inside the egress proxy container only
- **AND** neither the agent container nor any session container engine receives a mount to that directory

#### Scenario: Trusted mirror cache persists across sessions and projects on native guest storage
- **WHEN** session A in project A downloads an approved immutable artifact through the mirror and exits, and session B later launches in project B (or through another wrapper) with a matching mirror profile and CA trust store
- **THEN** session B's egress proxy reuses the cached artifact from `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` without writing to host shares or `tmpfs`
- **AND** recreating the Podman Machine wipes the cache cleanly

#### Scenario: Trusted mirror cache refuses host shares and writable mount overlaps
- **WHEN** `XDG_CACHE_HOME` points onto a host share (`virtiofs`, `drvfs`, `9p`, `vboxsf`, or `fuse.osxfs`), contains a symlink, has group/other permissions, or overlaps any agent-writable mount, workspace, state, installation, policy, or egress runtime path
- **THEN** launch fails before container creation naming the unsafe cache path without modifying existing permissions

#### Scenario: Read-only state never creates or mutates the trusted mirror cache
- **WHEN** `<P>_READONLY_STATE=1` is set
- **THEN** if `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` exists and passes native-path, ownership, permission, and SELinux validation, the proxy mounts it `/cache:ro,nosuid,nodev,noexec` without writing to it
- **AND** if `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` does not exist, the launcher does not create it and omits `/cache`
