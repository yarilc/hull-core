# Design

## Context

The workspace change `rename-to-hull` (workspace-root OpenSpec) is the family contract. Its `product-naming` spec and decisions D2 to D7 give the names, the neutral prefix, the harness notice, the legacy-name check and the order of work. This change applies them to the reference.

The checkouts already carry the new directory names. Until this change lands, `tests/test_propagate.py` and the tools still look for `claude-container` and `sandbox-container` siblings.

Before planning, an inventory of the tracked current-state files counted 407 distinct old-name tokens in 190 files. It excluded `openspec/changes/archive/` and `docs/validation.md`. The tokens fall into these families:

- product names and prefixes (`sandbox-container`, `SANDBOX_CONTAINER_*`, the sibling wrapper names);
- the machine and data names (`sandboxes`, `podman-sandboxes`);
- hyphenated identifiers (`sandbox-<stem>`);
- shared variables (`SANDBOX_*`);
- options (`--container-*`).

Most occurrences of the word "sandbox" are prose.

## Goals / Non-Goals

**Goals:**

- Rename every current-state name an operator, host or session sees, with an ordered substitution map applied by script and reviewed.
- Ship the reference tools that the wrappers and toolchains need for their own renames: sibling names, the adoption checklist and the legacy-name check.
- Release the result as `hull-ref-1`.

**Non-Goals:**

- Renaming these internal identifiers, which stay as they are:
  - `host_sandbox_dir`, `host_sandbox_root`, `allowed_host_sandbox_mount`, `check_host_sandbox_dir`, `sandbox_platform` and `sandbox_setup`;
  - `WRAPPER_HOST_SANDBOX_DIR`, `WRAPPER_HOST_SANDBOX_DRVFS`, `WRAPPER_WINDOWS_SANDBOX_*` and `HOST_SANDBOX_*`;
  - `Get-SandboxStateRoot`, `Get-SandboxConfigRoot`, `*SandboxConfigAcl*`, `sandboxConfigWin` and `sandboxStateWin`;
  - `tests/sandbox_profile.py` and test method names.

  The `WRAPPER_*` variables only pass values from the desktop entries to the core.
- Rewriting history: archived changes, `docs/validation.md`, parity history cells and the old release tags.
- Changing behavior other than names. The one exception is the broader neutral prefix (D3).

## Decisions

### D1. Ordered substitution map

The rules apply in this order. Later rules see the output of earlier ones.

| # | Pattern | Replacement | Covers |
| --- | --- | --- | --- |
| 1 | `sandbox-container`, `Sandbox-Container` | `hull-core`, `Hull-Core` | entry scripts, command, images (`localhost/hull-core-egress`, ...), labels `io.hull-core`, state `hull-core-egress`, `.config/hull-core`, repository URLs |
| 2 | `SANDBOX_CONTAINER` | `HULL_CORE` | environment prefix and every `HULL_CORE_*` setting |
| 3 | `claude-container`, `codex-container`, `antigravity-container`, `opencode-container`, `pi-container` (not after a letter or digit) | `hull-amber`, `hull-jade`, `hull-cobalt`, `hull-slate`, `hull-quartz` | sibling names in docs, tools and tests |
| 4 | `CLAUDE_CONTAINER`, `CODEX_CONTAINER`, `ANTIGRAVITY_CONTAINER`, `OPENCODE_CONTAINER`, `PI_CONTAINER` | `HULL_AMBER`, `HULL_JADE`, `HULL_COBALT`, `HULL_SLATE`, `HULL_QUARTZ` | sibling variables cited in docs |
| 5 | `CLAUDE_YOLO`, `CODEX_YOLO`, `ANTIGRAVITY_YOLO` | `HULL_<SUFFIX>_YOLO` | sibling bypass variables cited in docs |
| 6 | `podman-sandboxes` | `podman-hull` | the machine's WSL distribution |
| 7 | `sandboxes`, except after `Workspace\` or `Workspace/` | `hull` | the machine name, `.config/hull`, `.local/state/hull`, `%LOCALAPPDATA%\hull` |
| 8 | `sandbox-<stem>` for the stems `ref`, `egress`, `engine`, `home`, `test`, `toolchains`, `toolchain`, `mirrors`, `mirror`, `macos`, `runtime`, `build`, `wrapper`, `state`, `setup`, `tools`, `tls`, `image`, `fixture`, `dependency`, `agent` | `hull-<stem>` | tags, in-container paths, guard, engine labels and programs, libraries, `.hull-mirrors.json`, share marker, test images and temporary prefixes, the Maven mirror id |
| 9 | `SANDBOX-EGRESS` | `HULL-EGRESS` | the egress chain name |
| 10 | `SANDBOX_` (not after a letter, digit or `_`) | `HULL_` | shared variables and markers |
| 11 | `--container-` | `--hull-` | options |

Rule 7 leaves the example Windows workspace paths `D:\Workspace\sandboxes\...` as they are, because the workspace directory keeps its name. Rule 8 has no stem for prose compounds ("sandbox-derived") or for the names of archived changes (`persist-sandbox-data-on-host`), so both stay.

Some names need a hand edit rather than the map:

- the `display_name` `Sandbox` becomes `Hull core`;
- the parity row label becomes `Hull core (reference)`;
- the README title and description (D4);
- the `mirror-validation` text tied to an old release;
- the `## Purpose` of `mirror-validation`, which names an old release and checkout. A delta cannot change a Purpose, so a task edits the main spec directly.

Numbered tags in spec scenarios are illustrations, so they take the new prefix (`hull-ref-35`). Sentences about real tag history are rewritten without old tags.

Entry scripts move with `git mv` to `hull-core.sh` and `hull-core.ps1`. Their text does not change, because it holds no name.

### D2. Script, then review, then check

A throwaway script applies D1 to the tracked current-state files and leaves the excluded history alone. The diff is reviewed file by file. Then `tools/legacy-names.py` (D5) must pass on the checkout. This avoids hand edits across about 2,400 lines.

The shared files stay byte-identical across wrappers only through propagation. This change edits them here and nowhere else.

### D3. The neutral prefix becomes `HULL_`

`NEUTRAL_ENV_PREFIXES` in `network/agent_profile.py` changes from `SANDBOX_` to `HULL_`. Toolchains then cannot set any `HULL_*` variable, the product settings included. `toolchain-library` gains a scenario for it.

The rule that shared variables stay outside product prefixes needs no new code: the identifier scans already reject `hull_core` (this profile) and the siblings' `hull_<color>` in shared files. The profile's `identifiers` become `["hull-core", "hull_core"]`.

### D4. Harness metadata, titles and the notice

The profile schema gains an optional `harness` object with `name` and `vendor` strings. Validation requires it when `auth` declares a method. The fixture `agent` profile, which declares two synthetic methods, gains a synthetic harness. The `shell-agent` fixture and the reference profile get none.

`tools/render_docs.py` adds three computed values:

- `TITLE`: the profile name;
- `HARNESS_DESCRIPTION`: the tagline "Hardened Unprivileged Landlock Launcher for <harness name>.", or "Hardened Unprivileged Landlock Launcher: the reference shell and source of the shared hull components." without a harness;
- `AFFILIATION_NOTICE`: "<name> is an independent project and is not affiliated with or endorsed by <vendor>.", or empty.

The README template starts with `# {{TITLE}}`, a description line and the notice. The guides use `{{TITLE}}` where they used the display name for the product. They keep `{{DISPLAY_NAME}}` where text describes the agent. `MULTI_BLANK_RE` already folds the empty notice.

Alternative considered: notices written by hand in `agent/readme-notes.md`. Rejected, as in the workspace design.

### D5. `tools/legacy-names.py`

The tool is reference-only. It runs as `python3 -I tools/legacy-names.py [<checkout>]` and defaults to this checkout.

- **Tokens.** A name counts after a non-word character or right after an escape sequence such as `\n` in source code. It scans the tracked files that `git ls-files` lists for the old forms covered by D1:
  - product and sibling names, and their environment prefixes and bypass variables;
  - `podman-sandboxes`, and `sandboxes` as a path or machine name (after `/`, `\`, `'`, `"` or a backtick, and not after `Workspace`);
  - `sandbox-<stem>` for the D1 stems, `SANDBOX-EGRESS`, shared `SANDBOX_` variables, and `--container-`;
  - the agent image names of the old wrappers (`localhost/claude-code`, `localhost/codex-cli`, `localhost/antigravity-cli`, `localhost/opencode-cli`);
  - the old session homes (`/claude-home`, `/codex-home`, `/antigravity-home`, `/opencode-home`, `/pi-home`).
- **Exclusions.**
  - `openspec/changes/`, because archived and active changes are planning that describes the rename;
  - `docs/validation.md`, and `CHANGELOG.md` from its first released heading after `## [Unreleased]`;
  - the parity table in `docs/network-contract.md`. Its contract adoption cells name each repository's current pin, which stays a tag created before the rename until that repository adopts `hull-ref-1`; only propagation changes the table;
  - the tool itself and its tests.
- **Deliberate citations.** The tool lists the citations it accepts by path and token: the `container-launcher` requirement and the launcher test that give `--container-` no meaning, and the legacy-name check's own requirement and scenarios. A token elsewhere in the same file is still reported.
- **Output.** It prints `path:line: token` and exits 1 on any finding, and exits 0 when there is none.

`tests/test_legacy_names.py` runs it on this checkout and on synthetic fixtures. `tools/test-areas.json` maps both files. `tools/propagate.py --checklist` adds a `legacy` entry for the target. The toolchain changes run the tool from `../hull-core`.

Alternative considered: a shared test copied to every wrapper. Rejected, because its token list names the old wrapper brands, which the wrappers' identifier scans forbid in shared files.

### D6. Sibling names in tools and tests

- `tests/test_propagate.py` uses `hull-amber` as its sibling.
- `tools/propagate.py` writes `SIBLING = ROOT.parent / 'hull-core'` into a target's manifest and names `hull-core` in its messages and commit text.
- `tools/adoption-run.sh`, `tools/mirror-validate.sh`, `tools/mirror-validate.ps1` and `tools/windows-validate.ps1` use the new names and variables (`HULL_ADOPTION_*`, `HULL_MIRROR_VALIDATE_*`).

`propagate.py` already reads the target's profile as data, so it accepts a target that still carries old names and an old pin.

### D7. Spec deltas

The 121 requirements that name an old token get MODIFIED blocks generated by the D1 map. Four of them have a scenario title with an old token. A MODIFIED block cannot rename a scenario, so they return through REMOVED plus ADDED under a slightly different name:

- "Checklist commands for each changed component";
- "Adopted manifest names the reference";
- "Host data directory handoff on macOS";
- "Entry directory stays outside the writable mounts", split from the new "State mounts stay clear of machine and shared data" so that each statement stays under the length limit.

New requirements cover:

- the legacy-name check;
- harness metadata;
- the rule on shared variables;
- old option names.

### D8. Validation and release

The changed files are cross-cutting (`network/agent_profile.py`, `launcher/core.sh`, `tools/test-areas.json`), so the change runs `python3 -I tools/select-tests.py --full`. It records the selection and its `map sha256`, and runs the checks the session supports. Image builds need the new names (`localhost/hull-core`, ...) and pinned bases. When the session cannot build them, the runner modes are recorded as unavailable.

After the merge, the annotated tag `hull-ref-1` ("Reference hull: rename the family to hull") goes on the merge commit. The reference parity row becomes `Reference (hull-ref-1, shared launcher core)`.

The wrappers adopt `hull-ref-1` from their old pins. Their profiles must gain `harness` in the same adoption, because the shared validation requires it once they declare authentication methods.

## Risks / Trade-offs

- [The map reaches prose or history] → It uses explicit stems and exclusions, and the reviewed diff and the legacy-name tool catch the rest.
- [A token family is missed] → The legacy-name tool's pattern list is broader than the substitution stems for paths and images, and it fails the change.
- [macOS, Windows and PowerShell paths cannot run here] → Synthetic tests (`test_macos_launcher.py`, Windows shim tests through `tools/powershell.sh` when its image exists) cover what they can. The rest is follow-up after closure.
- [The guard and images carry new names] → Nothing stored in Git holds the old guard name. A prepared installation is rebuilt by setup under the new names. Old images and installations stay untouched (no migration).
- [Wrappers fail validation on adoption until they add `harness`] → This is intended. The adoption checklist and `docs/propagation.md` name it.

## Migration Plan

There is none for installations. In `docs/propagation.md`, the first adoption of `hull-ref-1` documents the identity rename steps of the workspace change (group 4).

## Open Questions

None. The notice wording can be tuned during review of the rendered README without changing the specs or the tasks.
