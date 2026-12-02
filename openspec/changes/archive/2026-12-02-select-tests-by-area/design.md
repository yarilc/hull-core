# Design

## Context

See proposal.md for the motivation.

**`tools/propagate.py` `checklist()` today** (lines 473-546) combines:
- prefix rules written in code (`any_changed(...)`);
- `MODE_TESTS`, a test-module-to-mode table;
- `MODE_ORDER`;
- `ENGINE_CASES`, the `-k` selections and the regexes that detect them in a target;
- the Windows and macOS manual steps as constants;
- `naming_modules()`, which finds the test modules that name a changed helper.

`docs/propagation.md` repeats the rules as a table. `tests/test_propagate.py` checks them on synthetic targets. Its fixtures name invented files such as `network/a.py`.

**Repository shape.** The reference tracks 162 files outside `openspec/`, among them:

| Path | Files |
| --- | --- |
| `tests/` | 49, plus 12 fixtures |
| `network/` | 33 |
| `docs/` | 12, plus 7 templates |
| `tools/` | 10 |
| `setup/` | 8 |
| `launcher/` | 1 file plus `engine/` (8), `windows/` (5) and `macos/` (2) |

**Static analysis of the 31 test modules** (AST imports with `sys.path` names resolved to repository files, plus path literals), done while writing this design:
- Imports reach 0-12 repository modules per test module.
- Literals name the files that tests copy, execute or read as data: the launcher, the entry scripts, recipes, fixtures and tools.
- `launcher/core.sh` runs seven Python entry points through `python3 -I`: `setup/toolchains.py`, `setup/mirrors.py`, `setup/engine.py`, `setup/diagnostics.py`, `setup/setup.py`, `network/session.py` and `network/qualify.py`. Imports cannot show these edges.

## Goals / Non-Goals

**Goals:**
- One file decides which checks exercise which paths, for the reference's own changes and for wrapper adoptions.
- The selection errors named in the proposal are fixed, and a guard keeps the map from going stale again.
- The selector's output can be pasted into a change's verification task.

**Non-Goals:**
- **Wrapper perimeter.** Deciding which shared unit tests a wrapper reruns is change 4. The checklist's host unit entry keeps today's rule.
- **Running the commands.** The selector prints them; `tools/parallel_tests.py`, the runner and the adoption runner run them.
- **Wrappers using the selector** on their own changes.

## Decisions

### D1. The map's format

`tools/test-areas.json` sits beside the tools that read it. It is JSON, because Python 3.9 has no `tomllib`.

```json
{"version": 1,
 "modes": {"test_setup": "--setup", "test_launcher": "--wrapper", "test_runtime": "", "...": "..."},
 "mode_order": ["--setup", "--setup-runtime", "--qualification", "--wrapper", "", "--network-feasibility",
                "--network-policy", "--mux", "--guard", "--network"],
 "mode_images": {"": ["agent"], "--qualification": ["agent", "toolchain"], "...": ["..."]},
 "ignore": ["LICENSE", ".gitignore", "docs/validation.md", "openspec/"],
 "full": ["tests/sandbox_profile.py", "tests/fixtures/", "tests/run-runtime.sh", "network/agent_profile.py"],
 "areas": [
   {"name": "launcher-core",
    "paths": ["launcher/core.sh", "sandbox-container.sh", "agent/launcher.sh"],
    "unit": ["test_launcher", "test_wrapper", "test_setup", "test_alignment"],
    "modes": ["--wrapper", "", "--network", "--qualification", "--setup-runtime"],
    "lint": ["shellcheck"]},
   {"name": "engine",
    "paths": ["launcher/engine/", "setup/engine.py"],
    "unit": ["test_engine", "test_image_pins"],
    "prepare": ["engine"],
    "selections": [{"mode": "", "name": "runtime-engine", "file": "tests/test_runtime.py",
                    "pattern": "(?m)^class SessionEngineTests\\b", "selection": "-k SessionEngineTests"}]}
 ],
 "prepare": {"engine": "podman build --pull=never --tag {agent}-engine:latest launcher/engine"},
 "lint": {"shellcheck": "bash tools/shellcheck.sh .", "powershell": "bash tools/powershell.sh .",
          "py39": "compile with Python 3.9: {files}"},
 "checks": {"diff": "git diff --check", "render": "python3 -I tools/render_docs.py --check",
            "openspec": "openspec validate {change} --strict"},
 "manual": {"windows": "...", "macos": "..."}}
```

**Pattern rules:**
- A pattern ending in `/` matches every path below that directory. A deleted file is matched like an existing one.
- Any other pattern is matched with `fnmatch.fnmatchcase` against the whole path.
- A path may match several areas; the selection is their union.

**`full`** lists the cross-cutting files that every module depends on:
- `sandbox_profile.py` and the fixture profiles, which every shared test loads;
- the runner;
- the profile loader.

The map and its library are not in `full`: a map edit changes what later changes select, not what the tests do. Their own area selects the guard and the propagation tests.

**The areas** follow the review's map (test review of 2026-12-02, report C), with the corrections below:
- **launcher core:** the core, the entry script and the agent part. Modes `--wrapper`, default runtime, `--network`, `--qualification` and `--setup-runtime`. ShellCheck.
- **core entry points:** the seven Python files above. `test_launcher` and `test_wrapper`, mode `--wrapper`.
- **setup:** `setup/`. Modes `--setup` and `--setup-runtime`, the Python 3.9 compile.
- **engine:** `launcher/engine/` and `setup/engine.py`. The engine image, the two engine selections, `test_engine` and `test_image_pins`.
- **guard:** `network/guard*`, `build-guard.sh`, `guard-build.Containerfile`. Modes `--guard`, `--qualification`, `--network` and `--setup-runtime`.
- **relay and multiplex:** `relay.py`, `mux.py`, `revisions.py`, `resolv.conf`. They are copied into the runtime image and used by the guard tests. Modes `--mux`, `--guard`, `--network` and the default runtime mode, with the runtime image rebuilt.
- **proxy, policy and session:** `proxy.py`, `policy.py`, `control.py`, `proxy_hardening.py`, `tls_client_hello.py`, `session.py`, `mirror*.py`. Modes `--network-policy` and `--network`.
- **qualification:** `network/qualif*`, `platform_check.py`, `release_acceptance.json`. Mode `--qualification`.
- **macOS:** `launcher/macos/`. The macOS manual step and the Python 3.9 compile.
- **Windows:** `launcher/windows/`, `*.ps1`, `tests/windows/`. `test_windows_bootstrap`, `test_windows_enter`, `test_alignment`, the PowerShell lint and the Windows manual step.
- **image:** the two `Containerfile`/`.containerignore` pairs. `test_image_pins`, `test_launcher` and `test_setup`; the default runtime mode and `--wrapper`.
- **harness:** `tests/fake_podman.py`. `test_launcher`, `test_wrapper`, `test_alignment` and `test_propagate`.
- **tools:** one area per tool, with its tests and checks: propagation and the adoption runner, rendering with `docs/templates/`, the parallel runner, mirror validation, the lint wrappers, and the map with `tools/areas.py` and `tools/select-tests.py` (`test_areas`, `test_propagate`).
- **docs:** `docs/`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `network/README.md`. `git diff --check`, plus the render check for the rendered documents.
- **openspec:** `openspec/changes/`. Strict validation of each changed change.
- **`.gitattributes`:** `test_alignment`.
- **ignored:** `LICENSE`, `.gitignore`, `docs/validation.md`.

`--qualification` for a `SHARED_CODE` path comes from a rule (D3), not from an area, so the map cannot drift from the list the gate digests.

### D2. One library, two readers

`tools/areas.py`, standard library only, holds:
- loading and schema validation of the map;
- path matching;
- the import resolver;
- `select(changed, tier)`.

It returns plain data: unit modules, modes with optional selections, preparation, lint, checks, manual steps and the reasons for `full`. The readers are:
- `tools/select-tests.py`, the command;
- `tools/propagate.py`;
- `tests/test_areas.py`.

Each one loads the library by file path, as `tests/test_propagate.py` already loads the tool.

### D3. Selection

**Changed files.**
- **Default:** `git diff --name-only <base>`, base defaulting to `HEAD`, plus `git ls-files --others --exclude-standard`.
- **With a second argument:** `git diff --name-only <base> <head>`.

**Unit modules.** The selected unit modules are the union of:
- each changed `tests/test_*.py` itself;
- each test module whose import closure reaches a changed file (D4);
- the `unit` of every area a changed path matches;
- every test module that names a changed test helper (`tests/*.py` that is not a test module), as `naming_modules()` does today.

**Modes.** The selected modes are:
- the `modes` of the matched areas;
- the mode of each changed test module, and of each test module that imports a changed test module. For example, `test_setup_runtime` imports `test_setup`'s helpers, and `test_guard` imports `test_network_runtime`. This rule was added during implementation: it replaces the old hand rule that a `tests/test_setup.py` change selects `--setup-runtime`;
- `--qualification` for any path in the reference's `SHARED_CODE`.

**Selections.** An area's `selections` apply unless the mode is selected in full.

**Lint and checks.**
- `diff` always.
- `py39` lists the changed `.py` files outside `tests/`.
- `openspec` lists each changed change directory.

**Tiers.**
- **Default:** the result above.
- **`--tag`:** selections are replaced by their full modes, and the unit entry becomes the whole discovery through `tools/parallel_tests.py`.
- **`--full`:** every unit module, mode, lint and check, as for a `full` path.

**Output.** The command prints, in groups:
- the images to prepare;
- `python3 -B tools/parallel_tests.py <modules>`;
- the lint commands;
- the checks;
- the runner commands in `mode_order`;
- the manual steps.

Each command appears once. The output ends with any unmapped or `full` paths and their reasons, and `map sha256 <digest>`. `--json` prints the same data for other tools.

### D4. Import closure without running code

The resolver parses every tracked `.py` file with `ast`:
- `import x` and `from x import …` name a module `x`;
- `x` resolves to `<dir>/x.py` in the importing file's own directory first, then in `network/`, `setup/`, `tests/`, `launcher/macos/` and `tools/`, which are the directories the tests put on `sys.path`;
- an unresolved name, such as a standard library module, is ignored;
- an ambiguous one resolves to every candidate.

The closure of a test module is the transitive set of resolved files.

Files loaded with `importlib` from a path, or executed, are not imports. The map covers them (D1), and the guard checks the launcher's entry points (D6).

Alternative considered: importing each test module and reading `sys.modules`. Rejected:
- it runs module-level fixtures (`fixture_root`);
- it needs the runtime environment.

### D5. The checklist from the map

`checklist(target, changed, shared_code)` keeps its signature and output shape (`Entry` records). Its body becomes:
1. `areas.select(changed, tier='default')`, with `shared_code` from the new tag as today.
2. The modes, selections and preparation filtered by the target's runner and files:
   - `runner_modes()` stays;
   - a selection's `file` and `pattern` decide whether the target has the case, as `ENGINE_CASES` did.
3. The host unit entry: `tests.test_reference_copy`, `tests.test_alignment`, and the changed shared test modules and the target's modules that import them, when they have no offered mode. The import closure and the areas' `unit` lists do not enter this entry (proposal, Non-Goals). `--shared` replaces it when offered, as today.
4. Images from `mode_images` and the target profile's `images`. The manual steps come from the map.
5. An unmapped changed path selects every offered mode, and `report()` names it.

`MODE_TESTS`, `MODE_ORDER`, `ENGINE_INPUTS`, `ENGINE_CASES`, `WINDOWS_STEP` and `MACOS_STEP` move into the map. Ranges ending at older tags use the current map, because the tool and its map change together. Removed files of an old range still match their directory's area (D1).

`docs/propagation.md` step 1 replaces its table with:
- the map's location;
- `python3 -I tools/select-tests.py --tag <previous tag>` for the reference;
- `tools/propagate.py` for a wrapper.

### D6. The guard

`tests/test_areas.py`, the unit module of the map's own area, checks:

1. Every file of `git ls-files` outside `openspec/`, or of the tree walk when Git is absent (Docgen), matches an area, `ignore` or `full`.
2. Every mode that `tests/run-runtime.sh` offers appears in some area or in `modes`.
3. Every `SHARED_CODE` literal selects `--qualification` through `select()`.
4. Every target of a `python3 -I "$…/X.py"` line in `launcher/core.sh` selects `test_launcher`.
5. Every `unit` name exists as `tests/<name>.py`. Every mode is in `mode_order`. Every lint, check, preparation and manual name is defined. Every selection's `file` exists.
6. The scenarios of the two delta specs, as selector cases.

Each check has a mutation case on a copy of the map in a temporary directory: an uncovered file, a removed mode, a removed `SHARED_CODE` mapping, a removed entry-point mapping, an unknown name. Each case shows the check failing with the item's name.

### D7. Validation of the map against history

Before closure, the selector runs on the ranges of the last tags (`sandbox-ref-39` to `sandbox-ref-53`). Its output is compared with what each tag's record ran.

The comparison is recorded in `docs/validation.md`, with a row per range:
- what the selector adds;
- what it drops;
- the estimated time difference.

A range where the selector drops a check whose failure the record shows is a defect of the map, fixed before closure.

## Risks / Trade-offs

- **[The map misses a dependency that is neither an import nor a listed execution]** → Two safeguards:
  - unmapped and `full` paths select everything;
  - the history comparison (D7) checks the map against real failures.

  The full tier stays the rule before a tag's native follow-up and for releases, which is change 4.
- **[Ambiguous module names over-select]** → Over-selection only costs time. The resolver prefers the importing file's own directory.
- **[Changing the checklist changes what wrappers ran before]** → The spec scenarios name the new outputs. `tests/test_propagate.py` checks them, and the record states the differences.
- **[The map's `unit` lists drift from the tests' real coverage]** → The guard checks names and the launcher entry points. Coverage beyond that is reviewed through D7 and the per-change selector output in each record.
- **[Docgen has no Git]** → The guard's file walk falls back to the tree. The selector itself needs Git and runs on the host or in the Rocky image.

## Migration Plan

No migration. The selector is new. `tools/propagate.py` changes its source of rules, and the adoption runner consumes the checklist as before. Rollback is a revert of the change's commit. No tag is needed, because no shared file changes.
