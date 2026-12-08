# Proposal

## Why

`--hull-help` tells operators far less than the wrappers can do, and how much it
tells depends on the platform. On macOS the entry prints four lines about the
Podman Machine and setup, and never names `--hull-toolchain`, `--hull-mirror`,
`--hull-acl`, `--hull-netlog`, the session options or the environment
variables. On Windows the common help appears only while the dedicated machine
is already running. Even the full Linux help compresses each management command
into one syntax line between session options and about 65 lines of security
notes. No management command explains its own subcommands: `--hull-toolchain
--help` only prints a one-line usage error.

## What Changes

- `--hull-help` prints the same common help on Linux/WSL, macOS and Windows.
  The macOS and Windows entries print it after their platform part even when
  the machine is stopped, missing or Podman is not installed, without
  contacting the machine.
- The option list of the common help is grouped (session options,
  installation, management commands, information). Each management command
  gets a one-line purpose and a pointer to its detailed help. The environment
  section, setup guidance and security notes keep their current content.
- Each management command gets its own detailed help:
  `--hull-toolchain help`, `--hull-mirror help`, `--hull-acl help` and
  `--hull-netlog help`, with `--help` accepted as an equivalent. The detailed
  help names the command's purpose, the files or directories it uses, every
  subcommand and its arguments, examples and the related guide. It works on
  every platform without Python, an engine, a running machine or state. The
  one-line usage errors of these commands mention `help`.
- Help text has a single source. Templates in the reference are rendered per
  wrapper from its profile into committed help files, which every entry prints
  as they are. The renderer's check mode detects stale help files.
- **BREAKING** (wrapper authors only): the `agent_help` launcher hook is
  removed. Each wrapper moves its agent-specific help text into a static
  per-wrapper file that the renderer includes after the common variables.
  Operators see the same text as before.
- The installation inputs include the rendered help files, so installed copies
  on Linux, macOS and Windows serve help without the checkout.
- The macOS entry stops treating a bare `--help` as its own help. Like
  Linux and Windows, it passes `--help` to the session command, so
  `<name> --help` shows the agent's (or Bash's) own help on every platform.

Out of scope: moving the security notes out of the main help into
`docs/security.md`, and rewording the Linux-oriented notes for macOS and
Windows readers.

## Capabilities

### New Capabilities
- `wrapper-help`: the structure and content of the common help and of the
  per-command help of management commands, the shared rendered source that
  every entry prints, and the guarantee that help needs no engine, machine,
  Python or state.

### Modified Capabilities
- `shared-launcher`: agent-specific help comes from static per-wrapper help
  text instead of the removed `agent_help` hook.
- `macos-launcher`: help prints the common help after the macOS part, without
  Podman, a running machine or an installed release, and serves per-command
  help locally, and a bare `--help` reaches the session command
  like any other argument.
- `windows-launcher`: help prints the common help from the checkout or the
  installed copy after the Windows part, whether or not the machine runs, and
  serves per-command help locally without WSL.

## Impact

- Shared code: `launcher/core.sh` (`usage()` and the management-command
  dispatch), `launcher/macos/entry.py`, `launcher/windows/core.ps1`,
  `setup/common.py` (`MANIFEST`), the usage messages of `setup/toolchains.py`,
  `setup/mirrors.py`, `setup/acl.py` and `setup/netlog.py`.
- Reference tooling: `tools/render_docs.py` (help templates and rendering),
  `tools/propagate.py` (rendering help for sibling wrappers),
  `tests/test_alignment.py` (classification of the generated help files).
- Per-wrapper files: a new static agent help file replacing `agent_help` in
  `agent/launcher.sh` of `hull-core` and of the five sibling wrappers, plus
  their rendered help files.
- Documentation: `docs/launcher-contract.md` (hook table), `README.md` and
  platform guides where they describe help.
- Tests: `tests/test_launcher.py`, `tests/test_macos_launcher.py`,
  `tests/windows/shim_tests.ps1`, `tests/test_render_docs.py`,
  `tests/test_propagate.py` and the setup tests that check help.
- No change to session behavior, network modes, mounts or management command
  semantics.
