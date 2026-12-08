# Design

## Context

See proposal.md - Why. The current help sources are:

- `launcher/core.sh` `usage()`: a Bash heredoc with `@TOKEN@` placeholders,
  filled at run time from the profile (`AGENT_CREDENTIALS`, policy hosts,
  names, image, default mode) and from the `agent_help` hook of
  `agent/launcher.sh`. It uses builtins only, so help works without `sed`,
  readlink, Podman or timeout.
- `launcher/macos/entry.py`: four hard-coded lines. The Darwin branch of the
  entry script goes straight to Python. The macOS `/bin/bash` is 3.2, which
  cannot run `core.sh`.
- `launcher/windows/core.ps1` `Write-WindowsHelp`: the Windows part, then
  `core.sh --hull-help` run through `wsl.exe` only while the distribution is
  running.
- The management modules (`setup/toolchains.py`, `mirrors.py`, `acl.py`,
  `netlog.py`) print a one-line usage error for anything they do not
  recognize, including `help` and `--help`.

All five sibling `agent_help` hooks print static text with no run-time value.
Every piece of the common help is therefore fixed per wrapper. Only the
platform parts differ between entries.

The reference already renders per-wrapper text from shared templates:
`tools/render_docs.py` renders `docs/templates/*.md.tmpl` with a target's
`agent/profile.json` and `agent/readme-notes.md`, has a `--check` mode, and
`tools/propagate.py` calls it for every sibling.

The installed copies on all three platforms come from `MANIFEST` in
`setup/common.py`: the Linux release, the macOS private copy
(`setup_inputs()`), and the Windows copy (`common.py --manifest`).

## Goals / Non-Goals

**Goals:**
- One source for every help text, printed byte for byte by the Bash, Python
  and PowerShell entries.
- Help with no run-time dependency beyond reading a file of the checkout or
  installed copy.
- Per-command help reachable from the command the operator is already
  typing.

**Non-Goals:**
- Run-time help content that depends on the environment (saved mode, machine
  state, installed toolchains).
- Localized help or a pager.
- Changing what any management subcommand does.

## Decisions

### D1. Pre-rendered help files per wrapper, from reference templates

Templates live in the reference only, at
`docs/templates/help/<topic>.txt.tmpl` for the topics `main`, `toolchain`,
`mirror`, `acl` and `netlog`. `tools/render_docs.py` renders them for a
target into the committed per-wrapper files `help/<topic>.txt`, with the
existing `{{TOKEN}}` syntax. The tokens cover the names, prefix, image,
configuration paths, default mode, the network and provider sections (from
the profile and `agent/policies/default.json`) and the agent part (from
`agent/help.txt`). `--check` also compares the help files, and
`tools/propagate.py` writes them for siblings exactly as it writes the
rendered docs.

The rendered files carry no generated-file notice, because entries print them
verbatim. The check is what keeps them current.

Alternatives considered:
- *Keep the Bash heredoc and port its substitution to Python and
  PowerShell:* three renderers of the same logic, and `agent_help` still
  cannot run on macOS or Windows.
- *Render at run time in each entry from templates and the profile:* the same
  three-renderer problem, and a template error would surface only at help
  time on a user's host.
- *Templates under `launcher/`:* `launcher/` is copied unchanged to siblings,
  and rendered text contains agent identifiers that the alignment scan
  forbids in shared files. Templates stay reference-only like the docs
  templates. The rendered `help/` directory is per wrapper.

### D2. `agent_help` becomes `agent/help.txt`

Each wrapper's agent-specific help moves verbatim from its hook into
`agent/help.txt` (LF, ASCII), which the renderer inserts after the common
variables. The core stops calling the hook. `tests/test_alignment.py` fails
when an agent part still defines `agent_help`, so a wrapper adoption cannot
silently lose its help text. `docs/launcher-contract.md` drops the hook from
its table. The hook text uses wrapper-literal names (for example
`HULL_AMBER_YOLO`). The file keeps them literal: it is per wrapper, so the
identifier scan does not apply.

Alternative: a `help` field in `agent/profile.json`. Rejected because
multi-line aligned prose in JSON is hard to edit and review, and the
`readme-notes.md` precedent already uses a sibling text file.

### D3. Help topic dispatch in each entry, before any prerequisite

| Entry | `--hull-help` | `--hull-<cmd> help` / `--help` |
|---|---|---|
| `launcher/core.sh` | first loop in `core_arguments()`, as today, prints `help/main.txt` | checked before the `python3` test of each management branch; prints `help/<topic>.txt` |
| `launcher/macos/entry.py` | macOS part, then `ROOT/help/main.txt` | `args == ['--hull-<cmd>', 'help' or '--help']`, before the platform check and any machine call |
| `launcher/windows/core.ps1` | `Write-WindowsHelp`, then `help\main.txt` of `$checkout`; the `wsl.exe` and machine queries of the help branch are removed | same exact two-argument match, before any Podman or WSL call |

`ROOT` and `$checkout` already resolve to the checkout or the installed copy,
so installed copies print their own release's help.

Bash reads the file with `IFS= read -r -d '' text < file` and prints it with
`printf '%s'`, keeping the builtins-only guarantee. A missing or unreadable
help file stops with `help file missing: <path>; reinstall or run setup` and
status 1, on every entry.

The local match requires exactly two arguments. `--hull-mirror help npm`
passes through to the module, which rejects it with its usage message. On
macOS and Windows, such an invocation therefore takes the ordinary
machine-backed path, which is acceptable for an invalid invocation.

`--hull-help` keeps precedence over everything, including
`--hull-toolchain --hull-help`, which prints the common help. One rule ("help
anywhere wins") is easier to explain than a topic inference.

### D4. Common help layout

The option list becomes four groups: *Session options* (`--hull-shell`,
`--hull-git-worktree`, `--hull-build`), *Installation* (`--hull-setup`,
`--hull-advanced-setup`, `--hull-qualify`), *Management commands*
(`--hull-toolchain`, `--hull-mirror`, `--hull-acl`, `--hull-netlog`, with
"must be the first argument" stated once in the group title) and
*Information* (`--hull-version`, `--hull-help`). Each management command
shows its purpose and `details: --hull-<cmd> help`. The pointer has no
wrapper prefix because the command name differs between entries
(`hull-core.sh`, `hull-core`, `hull-core.ps1`). Everything after the option
list keeps its current text, including the two trailing mirror and ACL
sentences that `usage()` prints after the heredoc today.

The internal fixed qualification probe option stays unlisted, as today.

### D5. Per-command help content

Each topic follows the same shape:

```
Usage: <wrapper> --hull-<cmd> <command> [argument]

<purpose, 2-3 lines>
<files/directories used, with the overriding variable>

Commands:            (Options: for netlog)
  <sub> <args>   <what it does, 1-3 lines>
  ...
  help           show this help

Examples:
  ...

See docs/<guide>.md for <topic>.
```

The content is taken from the current guides, not invented:
`docs/toolchains.md` for toolchains, and `docs/mirrors.md` for mirror
profiles, project ACLs and the traffic log. Platform-specific behavior, such as `restore`
on machine hosts, is named inline.

### D6. Usage errors mention help

The four modules append `| help` to their usage lines, and `core.sh` updates
its `launch-env` guard message to match. Internal subcommands (`launch-env`,
`snapshot`, `count`, `activate`, `retain`) stay unlisted.

### D7. Bare `--help` on macOS reaches the session command

`entry.py` drops the `args[:1] == ['--help']` shortcut, so only `--hull-help`
is the entry's own help, as on Linux (`core.sh`) and Windows (`core.ps1`). A
bare `--help` then travels through the guest transport like any other
argument and reaches the agent command, or Bash in the reference. This
needs the machine, as every session does.

Alternative: keep the shortcut as a macOS convenience. Rejected because the
same `<name> --help` would show the wrapper help on one platform and the
agent's help on the others. The agent's `--help` would also be unreachable
from the Mac.

### D8. Help reports no state on any platform

Help is static text on every entry. No entry queries Podman, the machine,
WSL, the installation or saved preferences to add a status line. Linux and
macOS already behave this way. Windows drops its machine-state lines. The
rule lives once in `wrapper-help`, so all entries follow it.

Alternative: a best-effort status line on every platform (machine state on
macOS and Windows, setup state and saved mode on Linux). Rejected because it
reopens the "help needs no Podman or engine" requirements, makes help slow
on machine hosts, and gives output that differs between runs.

## Risks / Trade-offs

- [Rendered files drift from templates in a sibling] → `render_docs.py
  --check` runs in the reference's unit tests and in the adoption checklist.
  `propagate.py` regenerates them on every adoption.
- [Removing `agent_help` breaks a sibling that adopts the shared core
  without moving its text] → the alignment check fails on a leftover
  definition, and the adoption checklist lists the move. The hook text is
  static, so the move is mechanical.
- [Windows help no longer tells the user that the machine is stopped or
  missing] → deliberate, so that help reports no state on any platform (see
  D8). The Windows part already explains that setup initializes the machine
  and launches start it. The state message still appears on the first
  launch, which is where it is actionable.
- [macOS and Windows readers see Linux-oriented notes in the common help] →
  accepted for now, because Windows already shows them today. Rewording is
  the excluded security-notes reorganization.
- [Shared tests assert exact help strings] → the shared tests switch to the
  fixture profiles' rendered help, which the tests render through the same
  tool instead of hard-coding the text.

## Migration Plan

1. Reference: add the templates, renderer support, `help/` and
   `agent/help.txt` for `hull-core`, the entry changes, `MANIFEST`, tests and
   docs. Remove `agent_help` from `hull-core/agent/launcher.sh` (the reference
   defines none today, so `agent/help.txt` is empty).
2. Tag, then propagate. Each sibling adoption moves its `agent_help` text to
   `agent/help.txt`, removes the hook, and lets `propagate.py` render
   `help/`. The adoption checklist covers it.
3. Rollback: reverting the reference tag restores the heredoc and the hook
   contract. A sibling that has not adopted keeps working on its previous
   tag.
