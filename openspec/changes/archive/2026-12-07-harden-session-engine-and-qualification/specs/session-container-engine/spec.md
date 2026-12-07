# session-container-engine Spec Delta

## ADDED Requirements

### Requirement: Nested engine defaults and PID-namespace-safe reconciliation
The session container engine's `containers.conf` SHALL enforce a default nested `pids_limit` (`512`) while keeping the rootless private namespace defaults and keeping `--systemd=always` and `--network=host`/`--network=none` functional. `engine_reconcile()` SHALL inspect both running and stopped engines (`ps --all`) and SHALL only remove engines whose owner label matches the caller's PID namespace and whose launcher process has exited.

#### Scenario: Stopped orphaned engine is reclaimed
- **WHEN** a previous launcher crashes leaving a stopped session engine container in the same PID namespace
- **THEN** a subsequent launch's `engine_reconcile()` detects it via `ps --all` and removes the container with its anonymous volumes

#### Scenario: Engine owned by another PID namespace is left untouched
- **WHEN** an engine container carries an owner label with a different PID namespace inode than the current launcher
- **THEN** `engine_reconcile()` skips it without killing or removing it
