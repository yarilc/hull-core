# Session environment

Updated: 2026-12-23

What an agent session inside a Hull wrapper looks like, and its traps.

## Shape

- Sessions run on more than one host, and several entries below differ
  between them. On 2026-12-17 a session ran on Linux `aarch64`. On
  2026-12-18 one ran on Linux `x86_64` under WSL2 (kernel
  `6.18.58.1-microsoft-standard-WSL2`), with the workspace on a `9p` `drvfs`
  mount of the Windows drive. Both had host Python 3.11.2.
  - How to apply: check `uname -m` and `findmnt -T <workspace>` before you rely
    on a host-specific entry.
- `$HOME`, `/tmp` and `/var/tmp` are `noexec`, and `/tmp` is a 128 MiB `tmpfs`.
  `/hull-scratch` is native storage (`ext4` or `xfs`) that allows
  execution.
  - How to apply: point `HULL_TEST_TMPDIR` at a new `0700` directory under
    `.scratch/<topic>/`. Do the same with `OPENSPEC_TOOLCHAIN_TEST_TMPDIR` in
    `openspec-toolchain` and `DOCGEN_TEST_TMPDIR` in `docgen-toolchain`
    (otherwise the three macOS machine-lease cases in
    `tests/host/test_build_sh.py` skip).
  - On a `drvfs` workspace, use a new `0700` directory under
    `/hull-scratch/<topic>/` instead, and remove it afterwards. `drvfs` does
    not enforce file modes: every directory reads `0777`, so wrapper tests stop
    with `state directory must be private`.
- Podman is a rootless TCP service (`CONTAINER_HOST=tcp://127.0.0.1:2375`),
  with client 4.3.1 and server 6.2.0 on both hosts.
  - Without unrestricted network access, pulls failed on the `aarch64` host,
    and the `localhost` registry refused connections. With unrestricted
    network access (2026-12-21), the `aarch64` host pulled public images
    including ShellCheck (`linux/amd64` under emulation) and `uv`. On the
    `x86_64` host the engine pulled the pinned ShellCheck image from
    `docker.io`.
  - Check `podman images` for what is available. On 2026-12-17 (`aarch64`)
    that was `localhost/docgen:1.0.0` (Python 3.12.3),
    `localhost/al2023-systemd:1.0.0` (Python 3.9.25),
    `localhost/powershell:1.0.0` (`arm64`) and a Rocky Linux 9 image. On
    2026-12-18 (`x86_64`) it was the same without the PowerShell image, plus
    the pulled ShellCheck image and images of unrelated projects.
- Use Podman for missing tools, and keep host absolute paths in bind mounts,
  because the host service resolves them. `/toolchains/toolchains.md` lists the
  installed toolchains.
- The images have no Git. Mount a portable copy of the session's Git, with its
  own loader and libraries.
- There is no SSH and no `gh`. The user pushes, and checks on `origin` need a
  host.
- Outbound HTTPS can go through a filtering proxy that refuses some downloads
  (`502`).
  - How to apply: when a spike needs the internet, ask the user to enable
    unrestricted access for the session.

## Traps

- **Unix sockets:** on the `aarch64` host, `AF_UNIX` sockets are denied.
  - `tests.test_wrapper` `ProviderTests` fail on the session host and pass in
    `localhost/docgen:1.0.0`. For `test_wrapper` and `test_setup_wrapper` there,
    use `--user 1000:1000`, `--network=none`, the workspace read-only and
    `HULL_TEST_TMPDIR` on a `0700` directory of the container's own storage.
  - For that directory, `--mount type=tmpfs,destination=/work,tmpfs-mode=0700,U=true`
    works; Podman refuses `uid=` in `--tmpfs`. Point `HOME` there too: setup
    refuses an installation path under the world-writable `/tmp`. With it,
    `localhost/docgen:1.1.0` ran the Unix socket case of `test_setup_wrapper`
    on 2026-12-23.
  - `hull-slate`'s and `hull-quartz`'s `tests/run-runtime.sh` look only for a
    Unix Podman socket. On 2026-12-19 their scratch copies set it to the
    engine's own `/run/user/1000/podman/podman.sock`, as the other runners do
    for a TCP engine.
  - On the `x86_64` host they bind, and `tests.test_wrapper` passed on the
    session host, `ProviderTests` included.
- **Git clone on `virtiofs`.** On the macOS session workspace, a clone's
  `.git/config` can become invisible by path in less than a second. Git may
  then report a missing identity or configuration read error, or omit the
  configured remote. [Validation record](../../../docs/validation.md#change-clean-alignment-pending-and-privacy-clone-2026-12-22)
  - How to apply. Set `HULL_TEST_TMPDIR` to a new private directory under
    `/hull-scratch/<topic>/` for tests that clone. Listing `<clone>/.git`
    also makes the config visible again.
- **Test storage on the macOS `virtiofs` workspace.** The guest cache refuses
  a `TMPDIR` on `virtiofs`, so `test_launcher` and `test_wrapper` cases fail
  there. On native `/hull-scratch`, `shutil.copy2` and `copytree` stop with
  `EACCES` when they copy extended attributes from the workspace: the
  fixture root (`HULL_TEST_TMPDIR`) and `test_render_docs` fail there.
  [Validation record](../../../docs/validation.md#change-tune-session-engine-capacity-2026-12-22)
  - How to apply. For modules that import the fixture root, such as
    `test_launcher`, `test_wrapper` and `test_render_docs`, keep
    `HULL_TEST_TMPDIR` under `.scratch/<topic>/` (the clone tests above use
    `/hull-scratch` instead). Run `test_launcher` and `test_wrapper` with
    `TMPDIR` under `/hull-scratch/<topic>/`, and `test_render_docs` with
    `TMPDIR` under `.scratch/<topic>/`.
- **Runner modes:** without network access the wrapper runtime images are
  absent, so the modes exit 125 (image pull refused) or 1 ("Build the image
  first"), and are recorded as unavailable. Wrappers also refuse the TCP
  engine for `--hull-build`.
  - On the `x86_64` host, `hull-core` `tests/run-runtime.sh` works on the
    session engine once its images exist. On 2026-12-18 both images were
    built there in about 3 minutes, with `--secret
    id=build-ca,src=/hull-home/ca/bundle.pem`:
    - the guard toolchain, as `network/README.md` describes;
    - `localhost/hull-core:latest`, with `podman build` from the
      `Containerfile`, because `--hull-build` refuses the TCP engine.
  - `--guard` then ran without the three `test_guarded_multiplex_*` cases,
    which need a proxy image and a third container. Record:
    "Change `fix-non-dumpable-guard-tests`".
  - On the `aarch64` host with network access (2026-12-19), the same builds
    worked. `tests/run-runtime.sh` runs its runner as the session UID 501,
    which cannot write the engine-owned test volume.
    - How to apply: run a copy of it under `.scratch/<topic>/` with
      `--user 1000:1000` (the engine user) and `project_root` set to the
      checkout. Most modes need three containers in full; run case selections
      that fit two, and record the full modes as unavailable. Record: "Release
      `hull-ref-20`".
    - The six wrapper images built the same way, with the launcher's
      `build-inputs-hash` label. `--qualification` fits two containers with
      `-k QualificationContracts` and two runtime cases. Records: each
      wrapper's "Adoption of `hull-ref-20`".
    - From `hull-ref-21` every session starts its container engine, which
      the session engine cannot start (`newuidmap`). `--setup-runtime`
      therefore fails at the smoke session in every product, and
      `SessionEngineTests` stay unavailable. Test harnesses keep
      `<P>_ENGINE=0` by default. Records: "Release `hull-ref-21`" and each
      wrapper's "Adoption of `hull-ref-21`".
- **Fixture path length:** the `AF_UNIX` sockets of the setup tests stop with
  `AF_UNIX path too long` under a long `HULL_TEST_TMPDIR`.
  - How to apply: use a short directory such as `.scratch/<topic>/u-<name>`.
- **`/usr/local/bin`:** remove it from `PATH` for the full `hull-core` unit
  suite. Otherwise the npm fixture stalls on port 18081, which the session's
  relay holds, and
  `test_npm_install_uses_rewritten_tarball_in_a_fresh_cache` can hang a
  worker.
- **Systemd sample base on `aarch64`:** the pinned Rocky Linux base of
  `tests/systemd-sample.aarch64.Containerfile` (`583f…`) is the image of the
  `rocky9-systemd` toolchain. Where the library holds it, the reference
  resolves through the library's store with `--pull=never`, also in a
  restricted session (checked with `podman image inspect` on 2026-12-23).
  - How to apply: check `podman image exists <reference>` before preparing
    that base by hand.
- **Pinned images in a restricted session:** the engine pulls nothing there,
  so `podman pull` fails at name resolution. Only the session's processes reach
  the proxy, and only for hosts the operator opened as tunnel grants. Quay.io
  blobs redirect to `cdn01.quay.io`, which needs its own grant. Record:
  "Change `align-nested-task-limit`" (engine image preparation).
  - How to apply: ask the operator to open the registry hosts. With `curl`
    through the proxy, fetch the pinned index, the instance manifest of the
    engine's architecture, its config and its layers into
    `.scratch/<topic>/`. Check every digest and size. Pack an OCI archive whose
    `index.json` points at the pinned index, then `podman load` it and
    `podman tag` it with the pinned name. `FROM name:tag@digest` then
    resolves with `--pull=never`.
- **Linters:** with unrestricted network access, `tools/shellcheck.sh` pulls
  the pinned ShellCheck image and runs on both hosts (on `aarch64` under
  `linux/amd64` emulation, confirmed on 2026-12-21); without network access,
  the pull fails unless the image is cached. For PSScriptAnalyzer, use
  `localhost/powershell:1.0.0` with `--user 1000` where it exists (note that
  `docgen-toolchain`'s `tests/windows/build_ps1_tests.ps1` also needs
  `python3` in the same environment, which that image omits). The `mcr`
  PowerShell images are `amd64` and hang under emulation.
- **`--tmpfs`:** Podman client 4.3 rejects `--tmpfs` with `uid=`. Use
  `setpriv` to drop to a non-root user.
- **PTY:** a `script -qec` PTY run of `openspec init` hangs waiting for input.
- **macOS entry without a Mac:** mount a script that prints `Darwin` over
  `/usr/bin/uname` in `localhost/docgen:1.0.0`, and the Bash entry runs
  `launcher/macos/entry.py`. It covers only what needs no Podman Machine, such
  as `--hull-help` and `--hull-version`. Record: "Published-release check on
  macOS (2026-12-21)".
- **`git merge -F -`:** it does not read standard input. Use `-m`.
- **`pkill -f`:** `pkill -f <pattern>` kills its own shell when the command
  line contains the pattern.

## Known failures that are not regressions

- **`hull-core` unit suite:** the failing IDs in a session are listed, with
  their session reasons, in the record "Release `hull-ref-20`".
- **`al2023-systemd-toolchain`:** on `aarch64`, seven cases in
  `tests/test_build_sh.py` (4 fail, 3 error) and three cases in
  `tests/build_ps1_tests.ps1` fail because they omit `--arch`/`-Arch` and
  assert the default `x86_64` mirror filename. The `x86_64` CI is the
  reference.
- **`rocky9-systemd-toolchain`:** on `aarch64`, two unit tests fail because
  they expect `x86_64` digests:
  `test_smoke_dnf_mirror_passes_default…` and `SandboxCrossValidationTests`.
  The `x86_64` CI is the reference.
- **`--guard` control:**
  `test_existing_late_sockets_and_aliases_across_bind_roots` failed in its
  unguarded positive control on current engines, in sessions and on the
  release hosts: the standard OCI seccomp profile denies `AF_VSOCK` sockets
  with `EPERM`, even without the guard ("Windows Podman Machine `--guard`
  run (2026-12-23)"). `drop-unguarded-vsock-control` dropped that step in
  `hull-core`.
  - How to apply: in a wrapper, expect the same failure until it adopts the
    next `hull-ref`; record it as caused by the engine's profile.
- **`hull-core` guard fixture on `aarch64`:** since
  `host-runs-on-wsl-and-macos`, the fixture of
  `test_production_filter_and_landlock_on_real_rootless_kernel` follows the
  host's syscall numbers. It passed in an `aarch64` session on 2026-12-23
  ("Change `drop-unguarded-vsock-control`"). Its first run on the macOS
  Podman Machine's own engine, under SELinux, is the next Mac release run
  (see `open-items.md`).
- **`docgen-toolchain`:** it tracks six `.claude/skills` symlinks into the
  workspace root's `.agents/`. They dangle in CI, which is harmless.
