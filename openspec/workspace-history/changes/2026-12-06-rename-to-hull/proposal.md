# Proposal

## Why

The reference project and its five agent wrappers use names that are too generic (`sandbox`, `container`) or that carry commercial brands (`claude`, `codex`, `antigravity`, `opencode`, `pi`). Generic names collide with other tools on the host, and brand names in product names suggest an affiliation that does not exist. The tools are unreleased and have one user, so they can be renamed now without compatibility or migration work.

## What Changes

This umbrella change sets the family name and the naming rules across the 14 repositories of the workspace, and orders the per-repository changes that apply them.

- **BREAKING** Rename the family to **hull** (Hardened Unprivileged Landlock Launcher):
  - `sandbox-container` becomes `hull-core`;
  - `claude-container` becomes `hull-amber`;
  - `codex-container` becomes `hull-jade`;
  - `antigravity-container` becomes `hull-cobalt`;
  - `opencode-container` becomes `hull-slate`;
  - `pi-container` becomes `hull-quartz`.
- **BREAKING** Rename everything an operator or the host can see:
  - repositories, directories, entry scripts and installed commands;
  - environment prefixes (`HULL_CORE_*`, `HULL_AMBER_*`, ...), images, labels and state names;
  - the shared host and in-container namespace: the `hull` Podman Machine, `~/.config/hull`, `.hull-mirrors.json`, `/opt/hull-egress`, `/hull-home` and the shared `HULL_*` variables;
  - the wrapper options, from `--container-*` to `--hull-*`;
  - the release tags, from `sandbox-ref-N` to `hull-ref-N`, starting at `hull-ref-1`.
- Keep the names of the third-party harnesses only where they are needed to work with them: their commands, their own configuration variables and directories, provider hosts and policy profiles. Product names and titles lead with the hull name, and each wrapper states that it is not affiliated with the harness vendor.
- Keep internal code identifiers and the descriptive word "sandbox" in prose. Keep history unchanged: commits, archived changes, dated validation records and the old `sandbox-ref-*` tags.
- Rename the GitHub repositories and keep their history. The eight `*-toolchain` repositories keep their names and update their references. The workspace directory keeps its name.
- Provide no backward compatibility, aliases or migration of existing installations or state.
- Plan one change per repository for the implementation: the `hull-core` rename and its first tag, one adoption and rename change per wrapper, and the toolchain reference updates. This change holds the shared naming contract, the order, and the steps outside any repository.

## Capabilities

### New Capabilities

- `product-naming`: the names, prefixes and namespaces under which the launcher family presents itself to operators, hosts and sessions, and the limits on third-party brand names.

### Modified Capabilities

None in this planning root. Each repository's own change carries the deltas for its specs; for example, about 120 of the 325 requirements of `hull-core` name an old identifier.

## Impact

- Code and documentation in all 14 repositories: identity files, shared launcher, network and setup code, tools, tests, templates, guides and specs.
- GitHub: six repository renames under `yarilc`, with redirects from the old names.
- Local workspace: six checkout directories and their `origin` URLs. The operator removes old installations, images, Podman Machine and state by hand.
- The sibling directory names that the reference tools and the wrapper tests rely on.
