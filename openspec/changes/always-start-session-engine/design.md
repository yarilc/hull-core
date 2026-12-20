# Design

## Context

See `proposal.md` for the motivation. The current state is as follows.

- **Engine decision:** `setup/toolchains.py launch-env` prints a `store` line
  when an installed toolchain lists images and the store is not old-format.
  `launcher/core.sh` sets `engine_store` from it, checks the engine image in
  phase 5 and calls `core_engine_start` in phase 6 only when `engine_store` is
  set. With `<P>_TOOLCHAINS=0`, `launch-env` does not run, so there is no
  engine.
- **Netns ownership** (design D1 of
  `2026-11-25-replace-podman-delegation-with-session-engine`): the engine owns
  the session's network namespace and the session joins it with
  `--network container:<engine>`. An engine therefore cannot be added to a
  running session. This is why the first image needs a new session today.
- **Engine options** (`container_options()` in `setup/engine.py`): the store
  argument is required. It mounts `<store>/storage` read-only at
  `/var/lib/shared`, the engine image's additional image store, and labels the
  engine `hull-engine.store=<store>`.
- **Live updates:** containers/storage notices a writer's change through the
  store's lock files. The 2026-11-25 spike showed it for a store that already
  held images.
- **Empty store:** qualification already starts an engine on an empty
  read-only store made of `storage/overlay-images/images.lock` and
  `storage/overlay-layers/layers.lock` (`engine_case()` in
  `network/qualify.py`). No other file is needed for the engine to start.
- **Setup and qualification:** setup builds the engine image and its seccomp
  profile in every mode (`prepare_engine()`), and qualification runs the
  engine checks whenever the engine image exists. Restricted launches pass
  `--engine` to `qualify.py check` only when they start an engine.
- **Removal:** `running_engines()` lists engines whose `hull-engine.store`
  label names the library's store. `deletable()` refuses to delete images
  while that list is not empty.
- **Smoke:** setup's smoke check launches a real `--hull-shell` session.
  `smoke.py` already reads the namespace's interfaces from `/proc/net/dev`,
  because a session that joins an engine sees the host's `/sys`.
- **Settings:** `<P>_*` settings are a closed list (`SUFFIXES` in
  `network/agent_profile.py`, mirrored by the loop at the top of
  `launcher/core.sh`). The macOS and Windows entries forward every valid
  `<P>_*` variable by prefix. The managed launcher copies the caller's
  environment.

### Spikes

The spikes run before implementation starts, on a host with Podman and the
engine image: the macOS host in the Podman Machine `hull`, or the native Linux
host. This session has no engine image and cannot pull one. Each spike's
script lives under `.scratch/always-start-session-engine/`, runs with
`python3 -I <script>`, removes what it creates, and reports
`cleanup: nothing left`. Results are written here before the change closes.
The development session cannot nest an engine (`newuidmap: write to uid_map
failed`, record "Change `upgrade-session-engine-podman`"), so on 2026-12-20 the
user chose to implement first and to run the spikes on a host meanwhile.

- **S1. Does an engine started on an empty store see the first image that the
  store helper writes?**
  - Command: create the D3 skeleton in a new private directory. Start an
    engine with `container_options()` on it and `--network=none`, and run
    `podman --remote images` in it. Then run the store helper
    (`store_command(['pull', <digest ref>])`, or `load` of a saved image when
    the host cannot pull) against the same directory. Run `images` and
    `run --rm <ref> true` in the running engine again.
  - Expected: the second listing shows the image and the container runs,
    without restarting the engine. The store's marker reads `false`, and
    `store_format_old()` returns false.
  - Result (2026-12-20, Podman Machine guest on the macOS host, Linux
    7.2.11 `aarch64`, rootless Podman 6.2.1 with the `systemd` cgroup
    manager; the installed release's engine image with Podman 6.2.1;
    checkout `bf5539d`): passed. `initialize_store()` wrote the D3
    skeleton, and the engine started on it answered after 0.31 s and
    listed no image. The helper pulled Alpine by digest into the same
    store and wrote the marker `false`; `store_format_old()` stayed
    false. Without a restart, the running engine listed the image and
    `run --rm` of it exited 0. The script reported `cleanup: nothing
    left`. D3 stands as designed: no fallback.
- **S2. What does an engine add to session startup, and what does an idle
  engine cost?**
  - Command: 10 launches each of `<name> --hull-shell -c true` with
    `<P>_ENGINE=0` and with the engine, unrestricted and offline, timed with
    `/proc/uptime`. Read the engine's memory use with `podman stats
    --no-stream` after 60 idle seconds. Repeat the engine launches with the
    D6 polling interval.
  - Result (2026-12-20, the same host and engine image as S1): the
    engine-side parts ran; the session launches did not, because the
    installed release predates this change, and they move to the follow-up.
    Twenty store-less engines started with `--network=none`, ten polled every
    second and ten every 0.25 s as the launcher does, all answered on the
    first poll: 0.24 to 0.30 s (median 0.25) and 0.24 to 0.31 s (median
    0.26) after `podman run`. On this host the interval changes nothing; D6
    caps the wait after a missed poll at 0.25 s instead of 1 s. An engine
    idle for 60 seconds used 119.2 MB of memory (1.44 % of 8.3 GB), 0.72 %
    CPU and 39 PIDs. The script reported `cleanup: nothing left`.

## Goals / Non-Goals

**Goals:**
- The engine decision depends only on launch settings, never on the library's
  content.
- The library's store stays written only by `--hull-toolchain`. The launch
  only initializes an empty store, and never changes an existing one.
- A session started with `<P>_ENGINE=0` is the same as a session without
  library images today.

**Non-Goals:**
- Attaching an engine to a running session (see D1 alternatives).
- A setup preference to disable the engine permanently. Operators who want
  that export `<P>_ENGINE=0` in their shell profile. A preference can follow
  in a later change if needed.
- Changing the engine's budgets, hardening exceptions or qualification checks.

## Decisions

### D1. The launcher starts the engine unless `<P>_ENGINE` is false

`launcher/core.sh` reads `engine_enabled=$(boolean "${P}_ENGINE"
"${cfg_ENGINE:-1}")` next to `toolchains_enabled`, before any engine query,
and adds `ENGINE` to the settings loop and to `SUFFIXES`. Phase 5 checks the
engine image and phase 6 starts the engine when `engine_enabled` is 1,
whatever `engine_store` holds. `engine_store` only decides whether the engine
mounts the library's store. `CONTAINER_HOST` and `DOCKER_HOST` follow
`engine_enabled`. A restricted launch passes `--engine` to the qualification
check when `engine_enabled` is 1.

The setting is named `<P>_ENGINE`, next to the existing `<P>_ENGINE_IMAGE`, and
uses the same boolean values as `<P>_TOOLCHAINS`: unset or empty means on.

Alternatives:
- **Start the engine at the first image, from the launcher, during the
  session.** The session would have to own the namespace and the engine would
  join it with `ns:/proc/<pid>/ns/net`, which D1 of the 2026-11-25 design
  rejected because of PID reuse. A host-side watcher would also have to start
  and verify the engine and its budgets while the agent runs. This is too
  fragile for the gain.
- **A setup preference `engine: auto | always`.** Only operators who know
  about it would get the fix, and the behavior would differ between machines
  of the same operator.
- **Reuse `<P>_TOOLCHAINS=0` as the only opt-out.** It would tie two concerns
  together: a session without the library still has use for an engine
  (`build`, `load`, and `pull` in unrestricted sessions).

### D2. An engine without the library's store

`container_options()` takes an optional store. Without one, it adds neither
the `/var/lib/shared` mount nor the `hull-engine.store` label. The engine then
uses the engine image's own empty `/var/lib/shared`, which already has its
lock files. The launcher starts a store-less engine when:
- `<P>_TOOLCHAINS=0`;
- `launch-env` reports no `store` line because the store is old-format. Its
  existing warning, which today says the session gets no engine, now says
  the engine runs without library images.

Because a store-less engine carries no store label, `running_engines()` does
not count it. A store-less session therefore never blocks `remove`, nor
setup's deletion of an old-format store.

Alternative: mount an empty private directory as the store. This adds a host
path to the engine for no benefit.

### D3. The launch initializes an empty store when it is missing

`launch-env` prints the `store` line whenever the library is mounted, the
session has an engine and the store is not old-format, whether or not
toolchains list images. A launch with `<P>_ENGINE=0` passes `--no-engine`:
`launch-env` then neither checks nor initializes the store, so a broken
store never stops a session without an engine. Before printing the line, it
initializes the store when needed through one function in `setup/engine.py`
that qualification also uses:
- it creates `.images/storage/overlay-images/` and
  `.images/storage/overlay-layers/` with mode `0700`, and their lock files
  with mode `0600`;
- it opens each path with `O_NOFOLLOW`, creates only what is missing, and
  never truncates or rewrites an existing file;
- it refuses `.images` or `.images/storage` when it is a symbolic link or
  belongs to another user, with an error that names the path.

It takes no library lock. A concurrent `--hull-toolchain add` holds the lock
while it pulls, which can take minutes, and both writers only create missing
empty files, so the result is the same in any order. The skeleton writes no
`overlay/.has-mount-program` marker: a store without a marker is new
(`store_format_old()`), and the helper writes `false` when it first
initializes the driver.

If S1 shows that the helper or the running engine does not accept this
skeleton, the launch instead initializes a missing store by running the store
helper once (`store_command(['images'])`) under the library lock. That costs
one helper container, only on the first launch with a new library. Only the
body of the initialization function changes, not the tasks.

Alternative: initialize the store in setup only. A library created later by a
launch, or by `--hull-toolchain` from another wrapper, would have no store.

### D4. The removal message explains why every session blocks it

`deletable()` keeps its rule, but its message becomes:
`Cannot delete <refs> from the image store: every open session of any Hull
wrapper has a container engine that reads it, unless it was started with
<P>_ENGINE=0 or <P>_TOOLCHAINS=0 (<names>). Close those sessions, then run the
command again. The library is unchanged.` The macOS and Windows entries print
it unchanged, because they forward the guest command's output.

### D5. Guidance names the opt-out

These launcher messages name `<P>_ENGINE=0`:
- a missing engine image: `rerun --hull-setup to prepare it, or set
  <P>_ENGINE=0`, instead of `<P>_TOOLCHAINS=0`;
- an engine that does not start or answer;
- invalid budget or delegation states of the engine.

`network/qualify.py`'s `require_engine()` names it in its requalification
guidance. The `<P>_PODMAN=1` refusal states that sessions already have their
own engine, and that images are added with `--hull-toolchain add`.

### D6. Faster readiness polling

The readiness loop in `core_engine_start` polls every 0.25 s instead of every
second, within the same 30-second budget. Every session now waits for an
engine, and with whole-second steps an engine that answers after 1.1 s costs
2 s. S2 measures both intervals.

### D7. Setup smoke checks the default

`runtime_environment(..., overrides=False)` drops `<P>_ENGINE` along with the
other launch-only switches. The smoke session therefore always starts an
engine, and setup verifies on every installation what every default session
does. An engine that cannot start then fails setup with the D5 guidance,
instead of failing every later session.

### D8. Test harness defaults

The shared launcher tests (`LauncherCase`) and the runtime tests set
`<P>_ENGINE=0` by default. Engine cases opt in by removing it. This keeps
unrelated cases free of engine calls in the fake Podman log, and keeps
in-session runtime runs within the two-container limit that the operator
sets for sessions. New cases cover the default with the setting unset:
- an engine without library images;
- an engine with `<P>_TOOLCHAINS=0`;
- an invalid value;
- removal with store-less sessions only.

## Risks / Trade-offs

- **[Every session starts slower]** → D6 shortens the wait. S2 records the
  cost, and documentation names `<P>_ENGINE=0` for short one-off commands.
- **[Every session sees the host's `/sys` read-only and runs beside an engine
  with hardening exceptions]** → This is the accepted D1 trade-off of the
  2026-11-25 design, now for every session. Containment is unchanged and
  qualified. The security guide states it, and `<P>_ENGINE=0` removes it.
- **[Image removal now needs every session closed]** → D4 explains it.
  Sessions started without the store do not block. A finer rule, refusing
  only while an engine has containers of the image, is a follow-up in the
  shared memory's open items.
- **[An engine that cannot start now blocks every session]**, for example on
  a host without enough subordinate IDs for
  `--userns=keep-id:uid=1000,gid=1000` → Setup's smoke check (D7) finds it
  first, and every error names `<P>_ENGINE=0` (D5).
- **[More containers per session]** Restricted sessions now run three
  containers, and in-session runner modes fit fewer cases → D8 keeps the
  unrelated cases on one container fewer. Records name the cases that needed
  more containers than the session allows, as before.
- **[S1 fails]** → D3 names the fallback, which keeps the tasks unchanged.

## Migration Plan

1. Run S1 and S2 on a host while the implementation proceeds, and record
   their results above before the change closes.
2. Implement in `hull-core` with tests and documentation. Record the selected
   checks in `docs/validation.md`.
3. Add a `CHANGELOG.md` entry under `## [Unreleased]`: `Changed` for the
   engine in every session and the meaning of `<P>_TOOLCHAINS=0`, and `Added`
   for `<P>_ENGINE`.
4. Tag a new `hull-ref`, then propagate the shared files to the six wrappers
   (dry run, then `--apply`), whose adoptions carry the changelog entries.
5. Operators upgrade with setup. Qualified code changes, so restricted
   installations requalify once. Operators who relied on `<P>_TOOLCHAINS=0`
   for a session without an engine switch to `<P>_ENGINE=0`.

**Rollback:** setup's last-working-release rollback restores the previous
release. The empty store left in the library is valid for it: without a
marker the store is not old-format, the previous launch prints no `store`
line until a toolchain lists images, and its store helper writes into the
same skeleton.
