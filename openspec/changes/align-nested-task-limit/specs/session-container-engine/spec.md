# Spec Delta

## MODIFIED Requirements

### Requirement: Nested engine defaults and PID-namespace-safe reconciliation
The session container engine's `containers.conf` SHALL keep the rootless private namespace defaults and keep `--systemd=always` and `--network=host`/`--network=none` functional. `engine_reconcile()` SHALL inspect both running and stopped engines (`ps --all`) and SHALL only remove engines whose owner label matches the caller's PID namespace and whose launcher process has exited.

#### Scenario: Stopped orphaned engine is reclaimed
- **WHEN** a previous launcher crashes leaving a stopped session engine container in the same PID namespace
- **THEN** a subsequent launch's `engine_reconcile()` detects it via `ps --all` and removes the container with its anonymous volumes

#### Scenario: Engine owned by another PID namespace is left untouched
- **WHEN** an engine container carries an owner label with a different PID namespace inode than the current launcher
- **THEN** `engine_reconcile()` skips it without killing or removing it

## ADDED Requirements

### Requirement: Nested containers have no default task limit
A nested container started without an explicit task limit, such as `--pids-limit`, SHALL get no task limit of its own: only the engine's task budget bounds it, with the engine and the other nested containers. The engine's `containers.conf` SHALL set no `pids_limit`. The container-tests section of `docs/toolchains.md` SHALL state this, that one nested container can use the whole engine budget, and that `--pids-limit` limits one container where the engine has the `pids` controller.

#### Scenario: Nested container without a limit
- **WHEN** a nested container on an eligible engine with the `pids` controller is started without `--pids-limit`
- **THEN** its cgroup's `pids.max` reads `max`

#### Scenario: No nested default in the engine image
- **WHEN** the engine image's `containers.conf` is read
- **THEN** it sets no `pids_limit` in any table

#### Scenario: Nested task limits documented
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it states that nested containers have no default task limit, and that the engine's task budget bounds them together, so that one of them can use all of it
- **AND** it states that `--pids-limit` limits one nested container where the engine has the `pids` controller
