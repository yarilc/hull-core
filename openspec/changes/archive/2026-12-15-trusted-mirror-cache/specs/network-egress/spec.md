# network-egress Spec Delta

## MODIFIED Requirements

### Requirement: Qualification preflight resolves host-backed state and guest storage
Restricted preflight and local qualification SHALL resolve default shared configuration and shared directories through host-sandbox-aware helpers (`WRAPPER_HOST_SANDBOX_DIR`), validate every active guest cache and scratch bind source and any optional `--mirror-cache` directory against protected release, policy, egress runtime, and agent-writable mounts, bind mirror cache mode into the protected proxy manifest, and forbid `--mirror-cache` during qualification probes.

#### Scenario: Qualification on Podman Machine honors host sandbox root
- **WHEN** `network/qualify.py` builds the writable path set while `WRAPPER_HOST_SANDBOX_DIR` is active
- **THEN** it resolves the wrapper's default configuration directory and shared directories under `WRAPPER_HOST_SANDBOX_DIR` instead of `$HOME`
- **AND** it does not pass sibling wrapper paths or `shared/.agents` as writable

#### Scenario: Preflight rejects overlap between protected assets and guest cache or scratch
- **WHEN** restricted preflight receives guest cache or scratch writable bind paths alongside protected release, policy, or egress runtime files
- **THEN** sibling subdirectories under the session scratch root (`home/`, `work/`, `scratch-dirs/`, `session/`) pass overlap validation without false conflicts against protected release, policy, `release_stage`, or egress runtime paths
- **AND** any writable guest cache or scratch path overlapping a protected release, policy, or egress runtime path fails preflight before container creation

#### Scenario: Preflight rejects trusted mirror cache overlapping agent-writable or protected paths
- **WHEN** `network/session.py` or `network/control.py` receives `--mirror-cache` pointing at a symlink, non-`0700` directory, or a path overlapping any agent `--writable` mount, workspace, state, guest project cache, scratch, installation, policy, CA bundle, or egress runtime directory
- **THEN** preflight fails before proxy or agent container creation without mutating the directory

#### Scenario: Qualification probes reject persistent mirror cache binding
- **WHEN** `network/session.py` is invoked with `--probe` together with `--mirror-cache` (or `--mirror-cache-readonly`), or when a proxy container's `EGRESS_MIRROR_CACHE` / `EGRESS_MIRROR_CACHE_RO` environment disagrees with `/config/manifest.json`
- **THEN** startup fails closed before agent execution without starting the session
