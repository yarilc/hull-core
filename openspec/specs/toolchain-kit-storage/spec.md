# toolchain-kit-storage Specification

## Purpose

Define where the recipes of the Hull toolchain kits put the data their tools write in a session, on the storage classes that Hull provides, and how a kit states and tests the minimum Hull that provides them.

## Requirements

### Requirement: Package caches live in the session cache
A toolchain kit recipe SHALL point each download or package cache its tools keep, such as Go modules, the Maven local repository and the npm, pip and Cargo caches, at its own subdirectory of `/hull-cache`, so that the cache survives the session within the project's cache scope.

#### Scenario: Cache kept for the next session
- **WHEN** an agent downloads dependencies through a mirror in one session, and another session opens in the same project and state scope without read-only state
- **THEN** the package cache from the first session is found under `/hull-cache` and the dependencies are not downloaded again

#### Scenario: Cache directory created on first use
- **WHEN** a tool writes its cache for the first time in a session
- **THEN** it creates its subdirectory under `/hull-cache` without operator action

### Requirement: Executed data lives in the session scratch
A toolchain kit recipe SHALL point every directory from which its tools execute or load files they wrote, such as temporary build directories, build caches that hold executables and extracted native libraries, at `/hull-scratch`, and never at `/hull-cache`, which is `noexec`.

#### Scenario: Go runs a cached executable
- **WHEN** an agent runs `go run .` twice on the same package in one session
- **THEN** both runs succeed, without the agent setting `GOTMPDIR` or `GOCACHE`

#### Scenario: Native library loaded from scratch
- **WHEN** an agent runs `mvn -v` in a session
- **THEN** Maven prints no warning that it could not load its native console library

### Requirement: Recipes keep data off memory and home storage
No variable that a toolchain kit recipe sets SHALL point a cache or temporary directory at `/tmp`, `/var/tmp` or `/hull-home`, which are memory-backed or per-session home storage, and no recipe SHALL set `TMPDIR`.

#### Scenario: Recipe pointing at /tmp
- **WHEN** a kit's recipe sets a cache variable to a path below `/tmp`
- **THEN** the kit's unit tests fail and name the variable

### Requirement: Recipe checks need no session storage
The check command of a toolchain kit recipe SHALL succeed when neither `/hull-cache` nor `/hull-scratch` exists, because `--hull-toolchain add` runs it in a container that mounts neither.

#### Scenario: Registration on the host
- **WHEN** an operator registers a kit recipe with `--hull-toolchain add`
- **THEN** the recipe's check command exits `0` and the toolchain is added

### Requirement: Kits state the minimum Hull
A kit whose recipes use `/hull-cache` or `/hull-scratch` SHALL state in its README prerequisites that it needs a Hull release whose sessions set `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`, and how to check that in a session. Its README SHALL name no `hull-ref-N` tag; once the first Hull product release with these mounts is published, the README and `CHANGELOG.md` SHALL name that release.

#### Scenario: Operator checks the requirement
- **WHEN** an operator reads the prerequisites of a kit's README before that Hull product release exists
- **THEN** they state the two session variables and the command that shows them in a session, and name no `hull-ref-N` tag

#### Scenario: Kit release after the Hull release
- **WHEN** a kit with these recipes is released after the first Hull product release that provides the mounts
- **THEN** its README prerequisites and its changelog name that Hull product release as the minimum

### Requirement: Smoke tests refuse an older Hull
A kit smoke test SHALL check, before it uses the toolchain, that the session sets `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`, and SHALL otherwise fail with a message that names both variables and points to the README prerequisites. It SHALL then verify that the toolchain's variables carry the recipe's `/hull-cache` and `/hull-scratch` values.

#### Scenario: Session of an older Hull
- **WHEN** an operator runs a kit smoke test in a session without `HULL_CACHE_DIR`
- **THEN** the test exits nonzero before running the toolchain, with a message naming both variables and the README prerequisites

#### Scenario: Session of a current Hull
- **WHEN** an operator runs a kit smoke test in a session that provides both directories
- **THEN** the test verifies the cache and scratch variables of the toolchain and continues with its offline checks
