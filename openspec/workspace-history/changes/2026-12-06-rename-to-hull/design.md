# Design

## Context

See [the proposal](proposal.md) for motivation and [the naming spec](specs/product-naming/spec.md) for the required names. The current state that shapes the approach:

- **Shared code.** `sandbox-container` is the single source of the shared components (`launcher/`, `network/`, `setup/`, shared tests, `docs/templates/`). The wrappers copy them byte for byte from annotated `sandbox-ref-N` tags through `tools/propagate.py`. Each wrapper's `tests/test_reference_copy.py` pins the tag and commit.
- **Wrapper identity.** `agent/profile.json`, mirrored by `agent/launcher.sh`, defines each wrapper's identity: name, entry script, environment prefix, label namespace, images, state name, session home and harness values. `tests/test_alignment.py` keeps the two consistent. The derived names (installed command, `~/.local/lib/<name>`, `%LOCALAPPDATA%\Programs\<name>`, the `<agent image>-engine` image) follow the profile.
- **Shared namespace.** The shared code fixes the family-wide names itself:
  - the `sandboxes` Podman Machine and `~/.config/sandboxes`;
  - the `sandbox-toolchains` and `sandbox-mirrors` libraries and `.sandbox-mirrors.json`;
  - `/opt/sandbox-egress`, `/run/sandbox-egress`, `/tmp/sandbox-runtime`, `sandbox-egress-guard` and the `sandbox-engine*` names;
  - the shared `SANDBOX_*` variables;
  - the `--container-*` options;
  - the neutral prefixes in `network/agent_profile.py` (`NEUTRAL_ENV_PREFIXES`), which toolchains may not set.
- **Sibling directory names.** The tools rely on fixed names:
  - `test_reference_copy.py` uses `SIBLING = ROOT.parent / 'sandbox-container'` and `tools/propagate.py` rewrites that line;
  - the core's `tests/test_propagate.py` uses `claude-container`;
  - the eight toolchain repositories find the core as `sandbox-container`.
- **Identifier scan.** The scan in `test_alignment.py` matches each profile identifier as a case-insensitive substring. `claude` catches both `claude-container` and `CLAUDE_CONTAINER` today. A color word would not, and `slate` would match `translate`.
- **Specs.** About 120 of the core's 325 requirements, and 99 to 113 per wrapper, name an old identifier. Archived changes, dated validation records and parity history name them far more often.
- **Workspace and sessions.** The workspace directory is not a Git repository; its OpenSpec root holds this change only. Agent sessions cannot reach GitHub or package registries, so the operator renames repositories and pushes.

## Goals / Non-Goals

**Goals:**

- One naming contract, applied by one change per repository, in an order where each change works on the final directory names.
- A mechanical, reviewable rename driven by an explicit map, so that history and prose stay untouched.
- A check in every repository that stops old names from coming back.

**Non-Goals:**

- Renaming internal identifiers. Function and variable names such as `host_sandbox_dir`, `Get-SandboxStateRoot` and `WRAPPER_HOST_SANDBOX_DIR`, and the module `tests/sandbox_profile.py`, keep their names.
- Renaming capability ids such as `container-isolation`. "Container" is a generic term there.
- Rewriting history: commits, archived changes, dated validation records, released changelog entries, parity history cells and old tags.
- Renaming the toolchain repositories or the workspace directory.
- Changing behavior beyond names.

## Decisions

### D1. One umbrella change and one change per repository

This change holds the contract (the `product-naming` spec), the name map, the order and the steps that belong to no repository. Each repository implements its part in its own change, under its own validation and closing rules: the core tags its release and each wrapper adopts it through `tools/propagate.py`.

Alternatives considered:

- A single change with every delta of all 14 repositories. It would bypass the per-repository tagging, adoption and validation rules.
- Only a core change. The steps on GitHub and on disk would have no natural home.

The umbrella is not under version control. The per-repository changes record their own decisions in their own designs, citing this map.

### D2. Product map

| Old | New | Environment prefix | Images (`agent`, `-egress`, `-guard-toolchain`, `-engine`) | State | `display_name` |
| --- | --- | --- | --- | --- | --- |
| `sandbox-container` | `hull-core` | `HULL_CORE` | `localhost/hull-core...` | `hull-core-egress` | `Hull core` |
| `claude-container` | `hull-amber` | `HULL_AMBER` | `localhost/hull-amber...` (was `localhost/claude-code`) | `hull-amber-egress` | `Claude` |
| `codex-container` | `hull-jade` | `HULL_JADE` | `localhost/hull-jade...` (was `localhost/codex-cli`) | `hull-jade-egress` | `Codex` |
| `antigravity-container` | `hull-cobalt` | `HULL_COBALT` | `localhost/hull-cobalt...` (was `localhost/antigravity-cli`) | `hull-cobalt-egress` | `Antigravity` |
| `opencode-container` | `hull-slate` | `HULL_SLATE` | `localhost/hull-slate...` (was `localhost/opencode-cli`) | `hull-slate-egress` | `OpenCode` |
| `pi-container` | `hull-quartz` | `HULL_QUARTZ` | `localhost/hull-quartz...` | `hull-quartz-egress` | `Pi` |

Wrapper-owned variables and paths take the hull name:

- the approval-bypass variables `CLAUDE_YOLO`, `CODEX_YOLO`, `ANTIGRAVITY_YOLO`, `OPENCODE_CONTAINER_YOLO` and `PI_CONTAINER_YOLO` become `HULL_<SUFFIX>_YOLO`;
- the override variables `SANDBOX_CONTAINER_CONFIG_DIR`, `ANTIGRAVITY_CONTAINER_CONFIG_DIR`, `OPENCODE_CONTAINER_CONFIG_DIR` and `PI_CONTAINER_CONFIG_DIR` become `HULL_<SUFFIX>_CONFIG_DIR`;
- Pi's `PI_NPM_CACHE_SIZE` becomes `HULL_QUARTZ_NPM_CACHE_SIZE`;
- the core's configuration home `.config/sandbox-container` becomes `.config/hull-core`;
- Antigravity's in-image entrypoint `/usr/local/bin/antigravity-entrypoint` takes a hull name.

Each adoption change inventories the variables its own hooks define. The harness values stay native:

- `native.command`;
- `CLAUDE_CONFIG_DIR` and `CODEX_HOME`;
- `config_home` (`.claude`, `.codex`, `.gemini`, `.config/opencode`, `.pi`);
- `protected_env`;
- policy profiles and hosts;
- harness variables such as `PI_OFFLINE`.

`identifiers` lists `<name>` and `<name with underscore>` before the harness and vendor words; the core lists only `hull-core` and `hull_core`. Pi drops `pi-container`.

`display_name` stays the harness short name in the five wrappers. Setup prompts and messages use it to describe the agent ("Enable Claude permission bypass"), which is descriptive use. A product name there would be wrong: the bypass belongs to the harness. The core's `display_name` becomes `Hull core`, and its parity row becomes `Hull core (reference)`.

### D3. Shared namespace map

| Old | New |
| --- | --- |
| Podman Machine `sandboxes`; `~/.config/sandboxes`, `~/.local/state/sandboxes`, `%LOCALAPPDATA%\sandboxes` | `hull`; `~/.config/hull`, `~/.local/state/hull`, `%LOCALAPPDATA%\hull` |
| `sandbox-toolchains`, `/sandbox-toolchains` | `hull-toolchains`, `/hull-toolchains` |
| `sandbox-mirrors`, `.sandbox-mirrors.json` | `hull-mirrors`, `.hull-mirrors.json` |
| `.sandbox-macos-share-<token>` and its content `sandbox-macos-share` | `.hull-macos-share-<token>`, `hull-macos-share` |
| `/sandbox-home`, `/claude-home`, `/codex-home`, `/antigravity-home`, `/opencode-home`, `/pi-home` | `/hull-home` |
| `/opt/sandbox-egress`, `/run/sandbox-egress`, `/tmp/sandbox-runtime`, `sandbox-egress-guard`, `SANDBOX-EGRESS` | `/opt/hull-egress`, `/run/hull-egress`, `/tmp/hull-runtime`, `hull-egress-guard`, `HULL-EGRESS` |
| `sandbox-engine*` labels, programs and paths | `hull-engine*` |
| `/sandbox-test-tmp` | `/hull-test-tmp` |
| Shared `SANDBOX_*` variables and markers (`SANDBOX_TEST_TMPDIR`, `SANDBOX_TEST_STATE_ROOT`, `SANDBOX_RUNTIME_TESTS`, `SANDBOX_QUALIFICATION_OK`, `SANDBOX_GUARD_*`, `SANDBOX_ADOPTION_*`, `SANDBOX_MIRROR_VALIDATE_*`, and so on) | `HULL_*` with the same suffix |
| The toolchain repositories' `SANDBOX_CONTAINER_DIR` (path of the core checkout) and `SANDBOX_CHECKOUT` | `HULL_REFERENCE_DIR`, `HULL_REFERENCE_CHECKOUT` (not `HULL_CORE_DIR`, which would sit in the core's own prefix) |
| `--container-<option>` | `--hull-<option>` |
| `sandbox-ref-N` | `hull-ref-N`, from `hull-ref-1` |

Other names follow the same pattern. Each repository change lists the exact tokens it renamed in its own design.

### D4. A neutral `HULL_` prefix that also covers the product prefixes

`NEUTRAL_ENV_PREFIXES` changes from `SANDBOX_` to `HULL_`. Toolchains could not set `SANDBOX_*` before; now they cannot set any `HULL_*` variable, the wrapper settings included (`HULL_AMBER_NETWORK`). This is stricter than today, where toolchains could set `CLAUDE_CONTAINER_*`, and it is intended. Shared variables never start with a product prefix. `test_alignment.py` checks that rule against all six suffixes.

### D5. Titles and the non-affiliation notice come from the profile

The README and guide templates render the product name as the title and describe the harness ("hull-amber: a hardened Podman launcher for Claude Code"). The profile gains optional harness metadata, its full name (for example `Claude Code`) and its vendor's legal name (for example `Anthropic PBC`). The template renders the notice from these fields, and the alignment tests require them in every wrapper.

Alternative considered: a notice written by hand in each wrapper's `agent/readme-notes.md`. Rejected because nothing would keep it present or consistent.

### D6. A legacy-name check driven by the map

Each repository adds a check that scans tracked current-state files for an explicit list of old tokens:

- the six old product names and the old environment prefixes;
- `--container-`, `sandbox-ref-` and the shared `SANDBOX_` variables;
- the old paths and image names.

The word "sandbox" is not on the list.

The check excludes history:

- `openspec/changes/`, archived and active;
- `docs/validation.md`;
- the released sections of `CHANGELOG.md`;
- the parity table. Its contract adoption cells name each repository's current pin, which stays a pre-rename tag until that repository adopts `hull-ref-1`.

The check is the reference-only tool `hull-core/tools/legacy-names.py`, run on every checkout. It is not a shared test, because its token list names the old wrapper brands, which the wrappers' identifier scans forbid in shared files.

The rename itself is a scripted substitution over the same list, followed by review. This avoids hand edits across thousands of lines and keeps prose and history out of the substitution.

### D7. Order of work

```
P0  close and push current work      operator push of main and tags; remove the
                                     .release-ref59.* worktrees
         |
P1  GitHub and disk                  operator renames the 6 repositories on GitHub;
                                     the session moves the 6 checkout directories
                                     and sets each origin to the new URL
         |
P2  hull-core change                 rename, tools, templates, tests, specs,
                                     legacy-name check; tag hull-ref-1
         |
P3  five wrapper changes             adopt-hull-ref-1 with the identity rename,
    (any order)                      from sandbox-ref-58 (amber, jade, cobalt)
                                     or sandbox-ref-59 (slate, quartz)
         |
P4  eight toolchain changes          core path and variables, in-container paths,
    (after P2, parallel to P3)       .hull-mirrors.json
         |
P5  local cleanup and first setup    operator: old commands, installations,
                                     images, machine and state; hull setup
```

P1 comes before the code changes so that each later change works on the final sibling names. The wrappers' reference-copy tests and the toolchains' core discovery fail between P1 and their own change. Nothing is released in between, so this is accepted. Each wrapper adoption runs `tools/propagate.py` with the old pin first, then renames the wrapper's own identity in the same change. `propagate.py` reads the target profile as data, so it handles a target that still has the old names.

The current agent session runs from the old `claude-container` installation. Moving the checkout directory does not affect it. Claude Code's memory lives in the host `~/.claude`, keyed by the workspace path, so it survives both the directory moves and the new `/hull-home` mount point.

### D8. Repositories keep their history

GitHub renames keep commits, tags and issues, and redirect the old names. The local `origin` URLs move to the new names anyway, so nothing depends on the redirects. The toolchain repositories and the workspace directory keep their names (see the proposal).

## Risks / Trade-offs

- [A scripted substitution reaches history or prose] → It substitutes only the explicit tokens, outside the excluded paths. Each repository reviews its diff, and the legacy-name check covers what remains.
- [The identifier scan misses a new name or flags prose] → Profiles list the hyphen and underscore forms of `<name>`, never a bare color word.
- [The broader neutral prefix blocks a toolchain that set a wrapper variable] → None is known. A toolchain that needs one is a defect to fix in its recipe, not a reason to widen the prefix.
- [Wrapper tests and toolchain discovery fail between P1 and P3 or P4] → The phases run in order, and no release happens until P3 and P4 close.
- [The name hull exists elsewhere, such as the Helm "HULL" library chart] → Products use compound names (`hull-core`, `hull-amber`). The operator accepted the family name.
- [Sessions cannot reach GitHub] → The operator renames repositories and pushes. Sessions change only local paths and remotes.
- [Host-only checks of the renamed releases] → Each repository change lists its follow-up runs (WSL, native Linux, macOS, Windows 5.1), as today.

## Migration Plan

There is no migration of installations or state: the spec requires the old ones to stay untouched. In P5 the operator removes them:

- `~/.local/bin/*-container` and `~/.local/lib/*-container`;
- the `sandboxes` Podman Machine;
- `~/.config/sandboxes` and `~/.local/state/sandboxes`;
- the `localhost/*` images of the old names;
- on Windows, `%LOCALAPPDATA%\Programs\*-container` and `%LOCALAPPDATA%\sandboxes`.

Then the operator runs `--hull-setup` for each product. Harness configuration in `~/.claude`, `~/.codex`, `~/.gemini`, `~/.config/opencode` and `~/.pi` is native and carries over.

Rollback before a push means reverting a repository's merge or moving a directory back. After the GitHub renames, a repository can be renamed back on GitHub.

## Closing verification (2026-12-05)

Task 6.1:

- `hull-core/tools/legacy-names.py` reported no finding in any of the 14 repositories.
- A supplementary scan for wrapper-specific old names that the tool's list does not cover (`<old>-egress`, `localhost/<old>-guard-toolchain`, `antigravity-entrypoint`, `PI_NPM_CACHE_SIZE`, `localhost/pi-container`) found 6 lines in `hull-core/docs/launcher-contract.md`. They were fixed in `hull-core` (`618b0bc`), and the scan then found nothing.

Task 6.2 checked the `product-naming` scenarios against the merged repositories. These were synthetic and static checks; a real setup on a host is follow-up.

| Scenario | Evidence |
| --- | --- |
| Managed command, installation and Windows folder | Setup derives `~/.local/bin/<name>` and `~/.local/lib/<name>` from the profile name (`setup/common.py`), and the Windows shim derives `%LOCALAPPDATA%\Programs\<name>` (`launcher/windows/core.ps1`). Each profile's `name` is its hull name. |
| Wrapper options | `launcher/core.sh` handles only `--hull-*` options and names no `--container-` option. `hull-core`'s launcher test of `--container-setup` as an ordinary session argument passed. |
| Product identifier prefixes and wrapper-owned variables | The profiles declare `HULL_CORE`, `HULL_AMBER`, `HULL_JADE`, `HULL_COBALT`, `HULL_SLATE` and `HULL_QUARTZ`, `io.<name>` labels, `localhost/<name>` images and `<name>-egress` state. The approval-bypass variables are `HULL_<SUFFIX>_YOLO`. |
| Identifier scan coverage | Each profile's `identifiers` lead with `<name>` and `<name with underscore>`. The alignment scans passed in every repository. |
| Shared host names | `hull` machine (macOS and Windows), `~/.config/hull`, `hull-toolchains`, `hull-mirrors` and `.hull-mirrors.json` in the shared code. |
| Session paths | Every profile's home is `/hull-home`; the egress, guard and engine names are `hull-*` in the shared code. |
| Shared variables | The neutral prefix is `HULL_`. The toolchain tests that reject `HULL_TEST_TMPDIR` and a product setting passed in `hull-core`. |
| Release tags | `hull-ref-1` is an annotated tag (`e4a8405`). Every wrapper manifest pins it, and every parity row reads `Adopted hull-ref-1`. |
| Third-party names limited to interoperation | The harness commands, configuration directories and variables, protected variables, and policy profiles and hosts stay native in the five profiles. |
| Product titles and non-affiliation notice | Every README title is the product name. The five wrapper READMEs carry the tagline and the notice naming the vendor; the reference carries none. |
| No compatibility with the old names | No current-state file names an old name, so nothing reads or modifies old installations or variables. |
| Legacy-name check | It runs in `hull-core`'s unit tests and in every adoption checklist, and it passed in all 14 repositories. |

Unavailable in this session and pending on hosts:

- the runner modes of `hull-ref-1` and of each adoption;
- ShellCheck and PowerShell;
- the toolchains' session smoke tests;
- first setups and sessions on Linux, Windows and Apple Silicon.

Each repository's record lists them.

### Harness vendors (2026-12-05)

The operator gave the legal names used in the notices:

| Harness | Vendor's legal name |
| --- | --- |
| Claude Code | Anthropic PBC |
| Codex CLI | OpenAI, Inc. |
| Antigravity CLI | Google LLC |
| OpenCode | Anomaly Innovations, Inc. |
| Pi Coding Agent | Earendil Inc. |

The notice also covers the vendor's affiliates, because OpenAI operates through more than one entity (for example OpenAI OpCo, LLC).
