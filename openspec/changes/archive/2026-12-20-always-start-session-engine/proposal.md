# Proposal

## Why

A session gets its private container engine only when the toolchain library
already holds an image at launch. Since the session joins the engine's network
namespace, an engine cannot be added to a running session. On a new
installation, an operator who adds the first image toolchain from another
shell must close and reopen every session before any agent can use it. Later
images are visible live, so only the first one breaks the "no session restart"
promise of the toolchain library.

## What Changes

- **Every session starts its container engine**, in every network mode, for
  application and `--hull-shell` sessions alike, whether or not the library
  holds images. `CONTAINER_HOST` and `DOCKER_HOST` are always set in a session
  with an engine.
- **New launch setting `<P>_ENGINE`** (boolean, like `<P>_TOOLCHAINS`):
  `0`, `false` or `no` starts the session without an engine. The session then
  has no `CONTAINER_HOST` or `DOCKER_HOST`, no read-only host `/sys`, and no
  engine container with its hardening exceptions. A restricted launch with this
  setting needs no engine qualification.
- **Engine without the library's store:** with `<P>_TOOLCHAINS=0`, or when the
  library's store is in the old fuse-overlayfs format, the engine starts
  without the library's image store. It still serves `podman build`, `load`,
  and, in unrestricted sessions, `pull`, on session storage. **BREAKING** for
  the documented behavior of `<P>_TOOLCHAINS=0`, which today also omits the
  engine: use `<P>_ENGINE=0` for that.
- **Empty store at launch:** when the library is mounted and its store is
  missing, the launch creates an empty store, so the first image added during a
  session reaches its engine without a restart.
- **Image removal message:** `--hull-toolchain remove`, and an `add` that
  drops an image, still refuse to delete images while engines read the store.
  Every open session now has such an engine, so the message states that every
  open session of every Hull wrapper must be closed first, names those
  sessions, and confirms that the library is unchanged.
- Messages that today suggest `<P>_TOOLCHAINS=0` to avoid the engine, such as a
  missing engine image or a qualification without engine checks, suggest
  `<P>_ENGINE=0` instead.
- Every session now pays the engine's startup time, runs beside an engine
  container with the documented hardening exceptions, and sees the host's
  `/sys` read-only. Before this change, only sessions with library images paid
  these costs. Help, the README and `docs/toolchains.md` describe the costs and
  the opt-out.

Out of scope: refining the removal rule so that only engines with containers
of the removed image block it; serving container registries through the
dependency mirror; starting an engine in the middle of a running session.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `session-container-engine`: the engine starts in every session unless
  `<P>_ENGINE=0` (the presence requirement is renamed "Engine in every
  session"); it mounts the library's store only when the library is mounted
  and its store is in the current format; the launch initializes an empty
  store; engine launch errors name the opt-out; the documentation and wrapper
  help describe it.
- `toolchain-library`: the removal refusal explains that every open session
  that reads the store must be closed, and sessions whose engine does not read
  the store do not block it; the generated `toolchains.md` states that every session has an
  engine unless the operator started it without one.

The `windows-launcher` scenario "Session with library images" still holds and
is unchanged.

## Impact

- Shared code, copied to every wrapper:
  - `launcher/core.sh`: engine decision, store-less engine, environment
    variables, guidance messages;
  - `setup/toolchains.py`: `launch-env` store lines and empty store creation,
    removal message;
  - `setup/engine.py`: engine options without a store, one store skeleton
    shared with qualification;
  - `network/agent_profile.py`: the `ENGINE` setting suffix;
  - `network/qualify.py`: the shared store skeleton and the requalification
    guidance;
  - `setup/common.py`: setup's smoke session ignores an inherited
    `<P>_ENGINE`.
- Documentation: `docs/templates/` (help `main` and `toolchain`, README,
  toolchains and security guides) and `docs/launcher-contract.md`, rendered
  with `tools/render_docs.py`.
- Tests: `test_launcher` (harness default and engine cases), `test_toolchains`,
  `test_qualification`, `test_setup` smoke expectations, `test_macos_launcher`
  and the Windows shim tests for forwarding, and the runtime modes that start
  sessions (`tests/run-runtime.sh` default, `--network`, `--setup-runtime`).
- Setup: the smoke session now starts an engine, so setup exercises the engine
  on every installation. Qualified code changes, so installations requalify
  once.
- Propagation: a new `hull-ref` tag, then adoption by the six wrappers.
