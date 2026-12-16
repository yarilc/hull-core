# Design

## Context

See proposal.md for the motivation. The constraints that shape the approach:

- **Recipe values are literal.** The library writes each `env` value single-quoted into `env.sh` (`setup/toolchains.py`, `quoted` and `env_script`), and passes a default toolchain's variables with `--env` at launch. A recipe cannot refer to `$HULL_CACHE_DIR`; it names `/hull-cache` and `/hull-scratch` directly.
- **Session storage at `hull-ref-18`** (`storage-classes` capability):
  - `/hull-cache` is `rw,nosuid,nodev,noexec`, private, keyed by project and state scope. It survives the session, is cleared when the VM is recreated, and is backed by scratch under `<P>_READONLY_STATE=1`. `--hull-cache list|prune` manages it.
  - `/hull-scratch` is `rw,nosuid,nodev` and executable, private to one session, and removed when the session ends.
  - `/tmp` is a 128 MiB `tmpfs`, `noexec` unless the profile sets `exec_tmp`.
- **Registration check.** `--hull-toolchain add` runs the recipe's check command in a `--read-only` container with only a 256 MiB `noexec` `/tmp` and the library. Neither `/hull-cache` nor `/hull-scratch` is mounted there (`setup/toolchains.py`, `check`).
- **Protected variables.** `TMPDIR` is a protected session variable, so a recipe cannot set it. `GOCACHE`, `GOPATH`, `GOTMPDIR`, `MAVEN_OPTS`, `npm_config_cache`, `PIP_CACHE_DIR` and `CARGO_HOME` are not protected (checked against `agent_profile.NEUTRAL_ENV`).
- **Existing guidance.** `docs/toolchains.md` already tells recipe authors to put tool caches on `HULL_CACHE_DIR` and executable build and test scratch on `HULL_SCRATCH_DIR`. Only the kits lag behind.
- **Where specs live.** Each kit keeps its own main spec in its repository. Earlier family changes (for example `release-toolchains-v1-0-0`) edited kit specs directly in kit commits, while `hull-core` held the family capability.

### Spikes

All spikes ran on 2026-12-16 in this working session: a `hull-core` session at `hull-ref-18` on Linux aarch64, with `/hull-cache` and `/hull-scratch` on the guest disk, `/tmp` a 128 MiB `noexec` `tmpfs`, and the v1.0.0 kits installed in `/toolchains`. The module and scripts were under `.scratch/move-kit-caches/`.

- **S1. Does `go run` work with a `noexec` `GOCACHE`?**
  - Command: a one-file module, `GOTMPDIR=/hull-scratch`, then `go run .` twice, with `GOCACHE` on `/tmp`, on `/hull-cache` and on `/hull-scratch`.
  - Result with `GOCACHE` on `/tmp` or on `/hull-cache`: the first run passed. The second failed with `fork/exec <GOCACHE>/93/<hash>-d/spike: permission denied`, because Go executes the cached binary.
  - Result with `GOCACHE` on `/hull-scratch`: both runs and `go test ./...` passed.
  - Cache size: 33 MiB after two `go run`, 63 MiB after two `go run` and `go test`.
- **S2. Do the check commands need the mounts?**
  - Command: `go version`, `mvn -v` and `cargo --version`, with every cache and temporary path below the missing `/nonexistent`.
  - Result: each exited `0`. `mvn -v` printed `WARNING: java.io.tmpdir directory does not exist` and a jansi lock-file message.
- **S3. Where does jansi load its native library?**
  - Command: `mvn -v` with today's `MAVEN_OPTS`, then with `-Djava.io.tmpdir=/hull-scratch` added.
  - Result today: `Failed to load native library ... /tmp ... is not executable` and `UnsatisfiedLinkError`.
  - Result with `/hull-scratch`: no such line.
- **S4. Can the session run `hull-core`'s recipe validation?**
  - Result: `python3 -I setup/toolchains.py check <recipe>` refuses any recipe that a session started from the current directory could write. That holds even from `/` with the recipe on `/hull-scratch`.
  - Importing `toolchains.validate_recipe` from `hull-core/setup` and calling it on the current go and maven3.9 recipes worked.

## Goals / Non-Goals

**Goals:**
- Every cache the five language kits configure leaves the session `tmpfs`. Package caches persist on `/hull-cache`, and anything a tool executes after writing it lands on `/hull-scratch`.
- An operator learns from the README, the changelog or a smoke test that the new recipes need a Hull release whose sessions provide `/hull-cache` and `/hull-scratch` (`hull-ref-18` or later). They should not have to discover it from a failing build.

**Non-Goals:**
- A recipe `env` value that the launcher resolves to `HULL_CACHE_DIR` with a fallback (option B, rejected by the user).
- `TMPDIR` and the temporary files tools write there, such as pip's sdist builds: `TMPDIR` belongs to the session.
- Executables that `go install` or `cargo install` put on `/hull-cache`. They stay non-executable, in line with the library rule against self-installation in `toolchains.md`.
- Changes to `hull-core` shared code, templates, rendered documentation or tags.
- Kit releases, and the single `hull-ref-1+` mentions that are not duplicated (go, al2023-systemd, docgen, and rocky9's line 21).

## Decisions

### D1. Literal `/hull-cache` and `/hull-scratch` paths in the recipes

The recipes name the mount paths, which `storage-classes` fixes. A launcher-resolved `env` kind would need a new recipe schema, a reference tag and propagation to six wrappers. It would only protect the combination of a new kit and an old Hull, which the stated minimum already excludes.

### D2. One cache directory per ecosystem

The layout is `/hull-cache/go`, `/hull-cache/maven/repository`, `/hull-cache/npm`, `/hull-cache/pip` and `/hull-cache/cargo`. These caches do not depend on the toolchain version, so a future `node26` or `go` update reuses them.
- *Alternative:* one directory per toolchain name and version. Rejected because it downloads everything again at each upgrade and leaves stale caches behind.

### D3. Go: modules on the cache, builds on scratch

The recipe sets:
- `GOPATH=/hull-cache/go`, so the module cache is `/hull-cache/go/pkg/mod`;
- `GOCACHE=/hull-scratch/go-build`;
- `GOTMPDIR=/hull-scratch`.

The build cache holds executables that `go run` runs (S1), so it must be executable. It also stays per session, as it is today on `tmpfs`, so no session links objects that another one planted. `GOTMPDIR` names a directory that exists at session start, and that replaces the README instruction to create `.gotmp` in the workspace. Module downloads are verified against `go.sum` and the checksum database before they enter the module cache.
- *Alternative:* `GOCACHE` on `/hull-cache`. Rejected, because the second `go run` fails (S1).

### D4. Maven: repository on the cache, JVM temporary directory on scratch

The recipe sets `MAVEN_OPTS=-Dmaven.repo.local=/hull-cache/maven/repository -Djava.io.tmpdir=/hull-scratch`.
- The temporary directory fixes jansi (S3), and it moves Maven's own temporary files off the 128 MiB `/tmp`.
- It applies only to the Maven JVM: forked test JVMs and `java21` used directly keep `/tmp`.
- At registration, `mvn -v` warns that the directory is missing and still exits `0` (S2).
- *Alternative:* `-Djansi.tmpdir=/hull-scratch`. It is narrower, but it leaves Maven's other temporary files on `/tmp`.

### D5. npm, pip and Cargo: one variable each

The recipes set `npm_config_cache=/hull-cache/npm`, `PIP_CACHE_DIR=/hull-cache/pip` and `CARGO_HOME=/hull-cache/cargo`.
- `CARGO_HOME` holds the registry index, crate sources and git checkouts. Builds stay in the workspace's `target/`.
- `CARGO_BUILD_TARGET`, the linker and the mirror `--config` usage do not change.

### D6. How the minimum Hull is stated

Kit READMEs name Hull product releases and never a `hull-ref-N` tag. That is decision D5 of `align-toolchain-docs-and-pssa-pin`, and the go, node and rust README tests enforce it. The Hull product release with these mounts does not exist yet, so the user chose to state the requirement by what a session provides:
- **README.** Each kit's README prerequisites gain one line. It asks for a Hull release whose sessions set `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`, which `echo "$HULL_CACHE_DIR $HULL_SCRATCH_DIR"` shows in a session, and it names no `hull-ref-N` tag. The README's environment list and notes follow the new values.
- **Changelog.** The `CHANGELOG.md` `[Unreleased]` section gets a "Changed" entry with the new paths and the requirement. Until the kit release, that entry may name `hull-ref-18`.
- **Release.** When the kit is released after the first Hull product release with these mounts, the README prerequisite and the changelog name that release. The README tests of go, node and rust keep rejecting `hull-ref-`. Those of jvm and python gain the same assertion.

### D7. Smoke tests

- **Guard.** Every smoke script of the five kits, the mirror ones included, starts with the same guard before it sources an `env.sh`. The guard requires `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`. Otherwise it fails with `requires a Hull release whose sessions set HULL_CACHE_DIR=/hull-cache and HULL_SCRATCH_DIR=/hull-scratch; see the README prerequisites`.
- **Values.** The existing assertions on recipe values follow the new values.
- **Go.** `tests/smoke-go.sh` no longer sets a workspace `GOTMPDIR`. It runs `go test`, `go build`, and `go run .` twice.
- **Maven.** `tests/smoke-jvm.sh` checks that `mvn -v` prints no line about failing to load jansi's native library.

### D8. Kit unit tests

- `tests/test_build_sh.py` asserts the new recipe values, `env.sh` lines and notes.
- It also fails, naming the variable, when any `env` value of a kit recipe names a path below `/tmp`, `/var/tmp` or `/hull-home`, or when a recipe sets `TMPDIR`.

### D9. Validation in the session

- **Kit unit tests.** Each kit's unit tests run with `HULL_TEST_TMPDIR`, or with the kit's own temporary-directory variable, under `.scratch/move-kit-caches/`. The five kits run in parallel through Haiku subagents, each with a prepared script and log.
- **Recipe validation.** Every changed recipe is validated through `hull-core`'s `validate_recipe`, called from a scratch script (S4).
- **Offline smoke tests.** They run with `HULL_TOOLCHAINS_MOUNT` set to a scratch library. For each toolchain, that library holds an `env.sh` generated from the new recipe by `hull-core`'s `env_script`, plus links to the installed `/toolchains/<name>` files, which are the same versions.
- **Unavailable here.** Mirror smoke tests need a mirror-mode session. ShellCheck is unavailable in the session. Registration with `--hull-toolchain add` runs on the host. All three are recorded as unavailable and listed as follow-up.

### D10. Repositories and branches

- Each of the five kits, and rocky9-systemd for the residue, gets a branch `move-kit-caches-to-hull-cache`, merged into its local `main`.
- The kit specs are edited directly: in the requirement and scenario text, the `/tmp` values become the new values, and the README requirements state the minimum Hull as D6 does.
- In `hull-core`, the change adds the record to `docs/validation.md`, and the archive creates `openspec/specs/toolchain-kit-storage/spec.md`.

### D11. Residue

In node (lines 74 and 78), rust (lines 78 and 86) and rocky9-systemd (lines 95 and 107), the paired references are removed from the parentheses, because after the rename they name nothing:
- `` `hull-ref-1+` / `hull-ref-1+` `` is dropped, which leaves for example "Model B native terminal workflow";
- in rust's line 86, `` `hull-ref-1+` managed command and `hull-ref-1+` SELinux-compatible toolchain extraction `` becomes "managed command and SELinux-compatible toolchain extraction".

The go spec's README requirement (line 90) is rewritten anyway for `GOTMPDIR`. In the same edit it loses "Go mirror setup (`hull-ref-1+`)", which contradicts the README test that already rejects `hull-ref-`.

## Risks / Trade-offs

- **A new kit on Hull v1.1.0 fails to create its caches.** → The README prerequisite, the changelog entry and the smoke-test guard name the minimum. The kit release waits for the Hull release.
- **Kit v1.0.0 on the next Hull fills the 128 MiB `/tmp`.** → A follow-up for the next Hull product release: its changelog tells operators to update the language kits, and the kit releases follow it.
- **Persistent caches grow on the guest disk.** → `--hull-cache list|prune` and VM recreation clear them. Prune makes read-only directories writable before removing them (`setup/cache.py`), which covers Go's read-only module cache.
- **Cache reuse within a project.** → `/hull-cache` is shared by the Hull products and sessions of one project and state scope, which is the trust boundary of `storage-classes`. Go and npm verify downloads, and Cargo checks them against `Cargo.lock`. The Maven and pip caches are reused without verification inside that boundary. Executable build output stays per session (D3).
- **Concurrent sessions in one project.** → Go, npm and Cargo lock their caches. Two Maven builds writing the same local repository at once can race, as they do on any shared host repository. This is accepted and documented in the jvm README.
- **The Go build cache is no longer warm across sessions.** → It was not warm before either, because it lived on `tmpfs`. Modules, the costly part to download, now persist.

## Migration Plan

1. After upgrading to a Hull with `hull-ref-18` or later, operators register the new recipes with `--hull-toolchain add` (README).
2. The old `/tmp` caches disappear with the session, as before.
3. Rollback: register the v1.0.0 recipes again. The caches left on `/hull-cache` are unused and can be pruned.
