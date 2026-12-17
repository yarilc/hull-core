# Session environment

Updated: 2026-12-17

What an agent session inside a Hull wrapper looks like, and its traps.

## Shape

- Linux `aarch64`, host Python 3.11.2. `$HOME`, `/tmp` and `/var/tmp` are
  `noexec`.
  - How to apply: point `HULL_TEST_TMPDIR` at a new `0700` directory under
    `.scratch/<topic>/`. In `openspec-toolchain`, do the same with
    `OPENSPEC_TOOLCHAIN_TEST_TMPDIR`.
- Podman is a rootless TCP service (`CONTAINER_HOST=tcp://127.0.0.1:2375`),
  with client 4.3.1 and server 6.2.0.
  - Pulls fail, and the `localhost` registry refuses connections.
  - Check `podman images` for what is available. On 2026-12-17 that was
    `localhost/docgen:1.0.0` (Python 3.12.3), `localhost/al2023-systemd:1.0.0`
    (Python 3.9.25), `localhost/powershell:1.0.0` (`arm64`) and a Rocky Linux 9
    image.
- Use Podman for missing tools, and keep host absolute paths in bind mounts,
  because the host service resolves them. `/toolchains/toolchains.md` lists the
  installed toolchains.
- The images have no Git. Mount a portable copy of the session's Git, with its
  own loader and libraries.
- There is no SSH and no `gh`. The user pushes, and checks on `origin` need a
  host.

## Traps

- **Unix sockets:** `AF_UNIX` sockets are denied.
  - `tests.test_wrapper` `ProviderTests` fail on the session host and pass in
    `localhost/docgen:1.0.0`.
  - `hull-slate`'s `tests/run-runtime.sh` exits 125, because it needs a Unix
    Podman socket.
- **Runner modes:** the wrapper runtime images are absent, so the modes exit
  125 (image pull refused) or 1 ("Build the image first"). Record them as
  unavailable.
- **`/usr/local/bin`:** remove it from `PATH` for the full `hull-core` unit
  suite. Otherwise the npm fixture stalls on port 18081, which the session's
  relay holds, and
  `test_npm_install_uses_rewritten_tarball_in_a_fresh_cache` can hang a
  worker.
- **Linters:** ShellCheck's image cannot be pulled. For PSScriptAnalyzer, use
  `localhost/powershell:1.0.0` with `--user 1000`. The `mcr` PowerShell images
  are `amd64` and hang under emulation.
- **`--tmpfs`:** Podman client 4.3 rejects `--tmpfs` with `uid=`. Use
  `setpriv` to drop to a non-root user.
- **PTY:** a `script -qec` PTY run of `openspec init` hangs waiting for input.
- **`pkill -f`:** `pkill -f <pattern>` kills its own shell when the command
  line contains the pattern.

## Known failures that are not regressions

- **`hull-core` unit suite:** the failing IDs in a session are listed, with
  their session reasons, in the record "Release `hull-ref-19`".
- **`rocky9-systemd-toolchain`:** on `aarch64`, two unit tests fail because
  they expect `x86_64` digests:
  `test_smoke_dnf_mirror_passes_default…` and `SandboxCrossValidationTests`.
  The `x86_64` CI is the reference.
- **`docgen-toolchain`:** it tracks six `.claude/skills` symlinks into the
  workspace root's `.agents/`. They dangle in CI, which is harmless.
