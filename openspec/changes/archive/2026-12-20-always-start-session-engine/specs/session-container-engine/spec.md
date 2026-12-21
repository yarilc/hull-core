# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Engine for sessions with library images`
- TO: `### Requirement: Engine in every session`

## MODIFIED Requirements

### Requirement: Engine in every session
A session SHALL get a private container engine in every network mode, to application and `--hull-shell` sessions alike, whether or not the toolchain library is mounted or holds images. `HULL_CORE_ENGINE` set to `0`, `false` or `no` SHALL start the session without an engine, and `CONTAINER_HOST` and `DOCKER_HOST` SHALL then be absent from it. An unset or empty value SHALL start the engine, and any other value SHALL stop the launch before engine queries.

#### Scenario: Library with an image
- **GIVEN** the operator added a toolchain with an image
- **WHEN** an offline session starts
- **THEN** the session has a running engine and `CONTAINER_HOST` names it

#### Scenario: Library without images
- **WHEN** a session starts and the library holds only file toolchains, or no toolchains
- **THEN** the session has a running engine, `CONTAINER_HOST` and `DOCKER_HOST` name it, and the engine lists no library image

#### Scenario: Engine disabled for one launch
- **WHEN** a session starts with `HULL_CORE_ENGINE=0`
- **THEN** no engine container exists for it, even if the library holds images, and `CONTAINER_HOST` and `DOCKER_HOST` are absent

#### Scenario: Invalid engine setting
- **WHEN** a launch sets `HULL_CORE_ENGINE=maybe`
- **THEN** it exits with status 1 naming `HULL_CORE_ENGINE` and its accepted values, before any engine query

#### Scenario: Library mount disabled
- **WHEN** a session starts with `HULL_CORE_TOOLCHAINS=0`
- **THEN** the session has a running engine that mounts no library path, and the engine lists no library image, even if the library holds images

#### Scenario: First image added during a session
- **GIVEN** a session started while the library held no image
- **WHEN** the operator adds the first image toolchain
- **THEN** that session's engine lists and runs the new image without a restart

#### Scenario: Store written for fuse-overlayfs
- **GIVEN** the library's image store holds images and was written by an earlier Hull's store helper
- **WHEN** a session starts
- **THEN** its engine runs without the library's image store, the launcher warns with the rebuild guidance, and the application starts with the library's file toolchains

### Requirement: Engine mounts only the workspace and the image store
The engine container SHALL mount these host paths and no other:
- the session workspace, and the worktree parent when selected, at the same absolute paths;
- the library's image store, read-only, when the library is mounted and its store is in the current format;
- the host CA bundle, read-only, when host CA trust is enabled.

It SHALL NOT mount state, configuration, credentials, the installation or any host Podman socket.

#### Scenario: Workspace bind from a nested container
- **WHEN** a process in the session runs a container that bind-mounts `$PWD` from inside the workspace
- **THEN** the nested container sees the workspace files at that path
- **AND** files that the nested container's root creates there belong to the caller

#### Scenario: Host path outside the workspace
- **WHEN** a nested container bind-mounts a path outside the workspace, such as `/home` or `/etc`
- **THEN** it sees the engine image's own files, never the host's, and no state or credential directory is reachable

#### Scenario: Engine without the library
- **WHEN** the engine container of a session started with `HULL_CORE_TOOLCHAINS=0` is inspected
- **THEN** it mounts the workspace and, when host CA trust is enabled, the CA bundle, and no path of the toolchain library

### Requirement: Engine documentation
`docs/toolchains.md` (linked from `README.md`) SHALL describe:
- that every session has an engine unless `HULL_CORE_ENGINE=0`, its endpoint and how images reach it;
- its storage lifecycle and driver, budgets and hardening exceptions;
- that a session with an engine sees the host's `/sys` read-only;
- systemd containers and explicit nested limits: the engines where they work, the delegation exception, and what a test cannot exercise on an engine without controllers.

#### Scenario: Operator reads the documentation
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it shows how to add an image toolchain and run it from a session, and lists the engine's limits and exceptions

#### Scenario: Operator opts out of the engine
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it names `HULL_CORE_ENGINE=0`, states that the engine is started by default, and states what a session without an engine lacks: `CONTAINER_HOST`, `DOCKER_HOST` and the engine's startup time, hardening exceptions and read-only host `/sys`

#### Scenario: Systemd containers documented
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it shows how to run a systemd image from a session, names the platforms where it works, and states that resource-control unit settings have no effect on an engine without controllers

#### Scenario: Storage driver and keep-id cost documented
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it states that nested containers run on kernel overlay without FUSE, and that `--userns=keep-id` adds about 1.5 s to each nested container start on the measured host, while the default user namespace does not

### Requirement: Engine storage on kernel overlay
The engine SHALL mount the root file systems of nested containers and image builds with the kernel's overlay file system, with no mount program, both on its session storage and over the library's image store. It SHALL get no FUSE device. Any host that meets Hull's kernel requirement (Landlock ABI 3, which arrived in Linux 6.2) SHALL be able to run it, so no host check is added.

#### Scenario: Engine storage inspected
- **WHEN** a session engine that mounts the library's store reports its storage configuration
- **THEN** it uses the overlay driver with no mount program and native diffs, and keeps the library's store as an additional read-only image store

#### Scenario: Systemd target on the engine
- **WHEN** a session runs a library systemd image, such as `al2023-systemd`, on its engine
- **THEN** the container boots, with its root file system on kernel overlay and no FUSE process

#### Scenario: Engine without a FUSE device
- **WHEN** a process in the engine container looks for `/dev/fuse`
- **THEN** the device does not exist

## ADDED Requirements

### Requirement: Empty image store at launch
When the library is mounted for a session with an engine and its image store is missing or not initialized, the launch SHALL initialize an empty store in the current format, private to the caller, before the engine starts, so that an image the operator adds during the session reaches the running engine. The launch SHALL change no existing file of the store, and SHALL refuse a store path that is a symbolic link or belongs to another user. A launch without an engine SHALL not use the store.

#### Scenario: New library
- **GIVEN** a library that the launch creates, or one that holds only file toolchains
- **WHEN** a session starts
- **THEN** the library holds an empty image store that `--hull-toolchain add` accepts as a current-format store, and the engine mounts it read-only

#### Scenario: Store directory left by a failed add
- **GIVEN** a library whose store directory exists but holds no initialized store
- **WHEN** a session starts
- **THEN** the launch initializes the empty store, and the engine starts on it

#### Scenario: Existing store left unchanged
- **WHEN** a session starts on a library whose store already holds images
- **THEN** the launch changes no file in the store

#### Scenario: Unsafe store path
- **WHEN** the library's store path is a symbolic link, or belongs to another user
- **THEN** the launch fails before any engine or session container is created, naming the store path, `HULL_CORE_TOOLCHAINS=0` and `HULL_CORE_ENGINE=0`

#### Scenario: Session without an engine
- **WHEN** a session starts with `HULL_CORE_ENGINE=0` on a library whose store path is a symbolic link, or whose store is in the old format
- **THEN** the session starts, and the launch neither checks, initializes nor warns about the store

### Requirement: Engine errors name the opt-out
Every launch error caused by the engine SHALL name `HULL_CORE_ENGINE=0` as the way to start without one: a missing engine image, an engine that does not start or answer, and a restricted installation whose qualification lacks the engine checks. A restricted session started with `HULL_CORE_ENGINE=0` SHALL need no engine results in its qualification.

#### Scenario: Engine fails to start
- **WHEN** the engine container cannot start or does not answer within its timeout
- **THEN** the launch exits nonzero before the application runs, naming the engine and `HULL_CORE_ENGINE=0`

#### Scenario: Engine image missing
- **WHEN** a session would start an engine and the installation has no engine image
- **THEN** the launch exits with status 1 before the application runs, naming the image, `--hull-setup` and `HULL_CORE_ENGINE=0`

#### Scenario: Qualification without engine checks
- **WHEN** a restricted session would start an engine and the installation's qualification predates the engine checks or failed them
- **THEN** the launch stops before the application with requalification guidance that also names `HULL_CORE_ENGINE=0`

#### Scenario: Restricted session without an engine
- **WHEN** a restricted session starts with `HULL_CORE_ENGINE=0` on an installation whose qualification lacks the engine checks but is otherwise current
- **THEN** the qualification check requires no engine results, and the session starts without an engine

### Requirement: Engine setting in wrapper help
`--hull-help` SHALL list `HULL_CORE_ENGINE` with its default and the values that start a session without an engine.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--hull-help`
- **THEN** the output lists `HULL_CORE_ENGINE`, states that the engine starts by default, and states that `0`, `false` or `no` start the session without an engine
- **AND** no engine query or state creation occurs
