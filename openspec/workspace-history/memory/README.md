# Shared agent memory

Updated: 2026-12-26

What every agent of the Hull family should know about this workspace that no
repository records: where the family stands, open follow-ups, how the user
wants work done, and the traps of an agent session. Any agent may read it and
update it: Claude, Codex, OpenCode, Pi, Rovo Dev, Antigravity or another.

## Rules

- Read this file when a session starts. Open a topic file when the task needs
  it.
- Record only what later sessions need and no repository records. When a spec,
  a change, a `docs/validation.md` record or a commit already holds a fact,
  point to it instead of copying it.
- Keep one topic per file, as short bullet entries. A practice carries a "Why"
  and a "How to apply".
- When you change a file, update its `Updated:` line and its line in the index
  below. Commit the change in `hull-core`: on `main` when `hull-core` is clean
  on `main`, otherwise on the branch of the change you are working on. Push only
  when the user asks.
- When the repositories contradict an entry, correct or remove the entry
  instead of acting on it.
- This memory is published with `hull-core`. Name the user only as "the user"
  or "the operator". Write no email address, credential, token or account
  detail.
- Keep all agent instructions and notes in `AGENTS.md` or here. No harness
  keeps a private memory. A note that applies to one harness names that
  harness inside its entry.

## Index

- [status.md](status.md): releases, adoptions, local merges, published refs,
  CI, and WSL and macOS Podman Machine release hosts. Updated 2026-12-26.
- [open-items.md](open-items.md): the next `hull-ref-*` sequence, the next
  WSL and macOS Podman Machine host runs, the bbrelay push/publication and
  branch-deletion follow-ups, and candidate changes, with links to their
  records. Updated 2026-12-26.
- [working-practices.md](working-practices.md): how the user wants work done,
  beyond the `AGENTS.md` block: scope, limits, runner modes in change
  sessions, subagent runs, OpenSpec, maintenance, releases and adoptions,
  kits. Updated 2026-12-26.
- [session-environment.md](session-environment.md): what an agent session in a
  Hull wrapper looks like on each host, its traps and their workarounds.
  Updated 2026-12-23.
