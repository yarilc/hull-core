# Design

## Context

See `proposal.md`, Why. The current state that shapes the approach:

- **State on 2026-12-24, before the planning artifacts.** Each repository
  below is clean on `main` at:
  - `hull-core` `8b04148`;
  - `hull-cobalt` `d7e80ab`, `hull-jade` `27292a0`, `hull-slate` `229fe14`.

  The six wrappers pin `hull-ref-22`. The workspace is on `virtiofs` (Linux
  `aarch64` session of a macOS host). The session engine holds
  `localhost/powershell:1.1.0`, `localhost/docgen:1.1.0`,
  `localhost/al2023-systemd:1.1.0` and the Rocky Linux 9 image
  `459155a169a0`, but no `localhost/hull-core:latest`.

### Security guide sentence

- `docs/templates/security.md.tmpl` line 122, rendered at line 128 of
  `docs/security.md`, reads: "The runtime image bundles Bash, the base
  image's Node.js/npm (no npm package is installed), Python 3, Bubblewrap
  (`bwrap`), the Podman client, Git, `rg`, `nano` (`EDITOR`/`VISUAL`), `jq`,
  and archive utilities, installed from verified HTTPS sources over a
  digest-pinned base image."
- The seven `Containerfile`s:
  - all start from the same digest-pinned `node:24-bookworm-slim`, and all
    install `nano`, `bubblewrap`, `ripgrep` and `jq`;
  - `hull-amber`, `hull-jade` and `hull-quartz` run `npm install --global`
    for `@anthropic-ai/claude-code`, `@openai/codex` and
    `@earendil-works/pi-coding-agent`;
  - only `hull-core`, `hull-amber`, `hull-cobalt` and `hull-opal` set
    `ENV EDITOR=nano` and `VISUAL=nano`.
- `launcher/core.sh` passes `--env "EDITOR=nano" --env "VISUAL=nano"` to
  every session container, as `container-launcher` "Transparent invocation and
  terminal handling" requires. `docs/templates/linux.md.tmpl` already says so.
- No requirement of `hull-core` governs this sentence. The requirements that
  name `docs/security.md` cover access boundaries, budgets and hardening.
- `tools/render_docs.py` builds its tokens from the agent profile.
  `profile.harness` is absent for the reference shell and names the harness
  in each wrapper. No profile field says how an image installs its CLI.
  `hull-opal`'s harness is the Rovo Dev CLI of ACLI, which the image does not
  install with npm.
- `tests/test_render_docs.py` holds reference-only tests.
  `test_render_preview_against_sibling_wrappers` already renders every
  sibling checkout and skips when there is none, as in CI.

### Wrapper specs

- `container-session` is a wrapper-owned capability: `tools/spec-classes.json`
  does not name it, so `tests/spec_alignment.py` never compares it. The
  wrappers' `openspec/reference-exceptions.json` name it only in the reason
  text of their `runtime-image` entries ("Runtime image entrypoint").
- `hull-cobalt` and `hull-jade` line 9 is "### Requirement: Case-insensitive
  YOLO environment values". The bodies only add the native flag:
  `--dangerously-skip-permissions` for `agy`, and `--yolo` for Codex.
  `hull-slate`'s requirement for the same rule is "YOLO switch".
- `hull-slate` line 29, in "Physical bind paths and integration boundaries":
  "Only the workspace, the three host OpenCode directories (configuration,
  data and state), and an explicitly enabled service socket SHALL be
  host-writable." Line 114, in the "YOLO enabled" scenario of "YOLO switch":
  "the mounts, forwarded names, and delegation settings equal those of the
  same launch without YOLO". `container-launcher` "Leftover delegation opt-in
  is refused" now stops every launch with `HULL_SLATE_PODMAN=1`, so no
  session has a service socket or a delegation setting.
- A case-insensitive search of the three files for `socket`, `delegation`
  and `podman` finds only `hull-slate` lines. Lines 29 and 114 are the only
  ones that state removed behavior. The others are current: line 34 (Podman
  configuration is not mounted), line 41 (wrapper-generated Podman
  arguments) and line 128 (a tool that needs a named Unix socket is
  refused).
- The old title and the socket phrase also appear in historical records of
  `docs/validation.md`, which stay as they are.
- `openspec validate --specs` passes in the three wrappers (24, 23 and 23
  specs). `openspec validate container-session --type spec --strict` passes
  in `hull-cobalt` and `hull-jade`. In `hull-slate` it reports one existing
  warning, a requirement text over 500 characters in `requirements[0]`
  ("Consistent effective HOME and XDG layout").
- The dry run `python3 -I tools/propagate.py ../hull-<w> hull-ref-22 HEAD`,
  run during planning for the six wrappers, changes no checkout and prints:
  - `requirement work: 2`, the two `session-container-engine` requirements
    "Nested containers have no default task limit" and "Nested engine
    defaults and PID-namespace-safe reconciliation". Both are
    `missing (range)`, except the second in `hull-opal`, which is
    `different (range)`;
  - `rendered docs: README.md, docs/toolchains.md`. The tool reads the
    templates at the commit it is given, so a committed template change adds
    `docs/security.md` to this line.

### Ownership label

- `container-launcher` "Session containers carry one ownership label"
  (line 575): each session container carries
  `io.<name>.session=<private session token>` and no other `io.<name>.*`
  label. A container without that label is never removed or adopted. Its
  scenario "Container under a pre-rename prefix" has no case of its own.
- `launcher/core.sh` reaches a foreign `<prefix>-N` in two places:
  - **Listing:** it lists `ps --all --format '{{.Names}}'` and takes the
    next free index after every `<prefix>-<digits>` name. It never reads
    labels there.
  - **Collision:** a create that fails without publishing an ID checks
    whether the name exists. It then runs `inspect --type container` with
    the format `{{index .Config.Labels "<ns>.session"}}`. Any value other
    than the session's token makes the name foreign, and the next index is
    tried.
- `tests/fake_podman.py` answers that `inspect` with `foreign-session`, a
  token of another current session. It cannot model a container that lacks
  the current label. The naming cases, for example
  `test_existing_names_and_collision_retry`, cover both places only with
  current-namespace containers. The launcher tests use the `fixture-shell`
  profile, whose label namespace is `io.fixture-shell`.

### Selector

For the planned `hull-core` files, `tools/areas.py` `select()`, run during
planning, selects:

- the unit modules `test_alignment`, `test_launcher`, `test_macos_launcher`,
  `test_propagate`, `test_release_packaging`, `test_render_docs`,
  `test_setup`, `test_update_check`, `test_verify_published_release` and
  `test_wrapper`;
- the `--wrapper` runner mode;
- the checks `git diff --check`, `render_docs.py --check` and
  `legacy-names.py`;
- Python 3.9 compilation of `tests/fake_podman.py`, `tests/test_launcher.py`
  and `tests/test_render_docs.py`;
- `openspec validate polish-align-wrapper-specs-followups --strict`.

## Goals / Non-Goals

**Goals:**

- The tool sentence of every rendered `docs/security.md` is true for its
  product, and a test fails if a later edit makes it false for any checkout
  next to `hull-core`.
- Each wrapper requirement title names what its requirement states.
- `hull-slate`'s `container-session` describes no removed behavior.
- "Container under a pre-rename prefix" has a case that fails when the
  launcher removes, adopts or relabels such a container.

**Non-Goals:**

- No profile schema field and no new renderer token.
- No change to a `Containerfile`, an image, `AGENTS.md`, a wrapper's rendered
  `docs/security.md`, `tools/update-inputs.json` or a reference tag.
- No other rewording of `hull-slate`'s "Physical bind paths and integration
  boundaries", and no change to its "YOLO switch" title.
- No change to `hull-amber`, `hull-opal` or `hull-quartz`.

## Decisions

### D1. One neutral sentence in the template

The paragraph becomes:

> The runtime image bundles Bash, Node.js and npm from the base image,
> Python 3, Bubblewrap (`bwrap`), the Podman client, Git, `rg`, `nano`, `jq`,
> and archive utilities, installed from verified HTTPS sources over a
> digest-pinned base image. Every npm package or agent CLI that the image
> installs comes from pinned inputs, and every session sets `EDITOR` and
> `VISUAL` to `nano`. Change pinned inputs only with
> `{{ENV_PREFIX}}_MAINTENANCE=1` and rerun setup or qualification.

It stays one source line, as in the template today. Every clause holds for
the seven images and their launcher. The pinned-input clause repeats the
`runtime-image` scenario "every npm package or agent CLI it installs comes
from pinned inputs". `hull-core` re-renders `docs/security.md` with
`python3 -I tools/render_docs.py`.

Alternatives considered:

- **A token from `profile.harness`.** It tells the reference from the
  wrappers, but not an npm install from another installer. For `hull-opal`
  it would claim an installation that ACLI makes.
- **A profile field for the CLI installer.** A schema change and six profile
  edits for one documentation clause, against the assignment's constraint.
- **Per-wrapper text in `agent/readme-notes.md`.** The shared sentence would
  still be false, and the notes would contradict it.

### D2. A test that checks the sentence against its sources

`tests/test_render_docs.py` gains
`test_security_tool_sentence_holds_for_every_image`. For `hull-core` and for
every sibling checkout with an agent profile and a `Containerfile`, it
renders `docs/security.md` with the current templates and takes the section
"Included Tools & Image Pinning". The checkout's packages are the words of
its `Containerfile` step `install --no-install-recommends -y`, one per
backslash-continued line, up to the next `&&`. In one subtest per checkout,
it checks:

1. if the section contains "no npm package", the checkout's `Containerfile`
   runs no `npm install`;
2. every name in backticks in the tool list, the text between "bundles" and
   "installed from", is a key of a fixed map, and its package is among the
   checkout's packages. The map is `bwrap` to `bubblewrap`, `rg` to
   `ripgrep`, `nano` to `nano` and `jq` to `jq`;
3. if the section names `EDITOR` or `VISUAL`, the shared `launcher/core.sh`
   of `hull-core` passes `--env "EDITOR=nano" --env "VISUAL=nano"`. The
   wrappers adopt that file with the template, and planning found the same
   line in all seven checkouts.

The sibling checks run only where sibling checkouts exist, as in
`test_render_preview_against_sibling_wrappers`. In CI the reference's own
subtest still runs. Check 2 reads the package list, not the whole file,
because the `ENV EDITOR=nano` line of four `Containerfile`s would otherwise
pass for `nano`.

Alternatives considered:

- **Assert the new wording verbatim.** It would pin the text, not its truth.
- **Compare the section across profiles.** The old sentence was the same in
  every product and false in three, so sameness proves nothing.

### D3. Agent-named titles in `hull-cobalt` and `hull-jade`

- `hull-cobalt`: "### Requirement: Antigravity YOLO flag".
- `hull-jade`: "### Requirement: Codex YOLO flag".

Only the title line changes. The requirement text and scenarios stay
unchanged. The titles keep the wrapper's own YOLO term and name the agent
fact that makes the rule the wrapper's own, as `wrapper-spec-alignment` "A
wrapper's own capability holds only its agent's rules" asks.

Alternatives considered:

- **`hull-slate`'s "YOLO switch".** The same title in three own capabilities
  reads as the case "Same rule in several wrappers", although each states a
  different native flag.
- **A title with "approval bypass".** It echoes the product requirement
  "Approval bypass preference validation", the rule that moved away.

### D4. `hull-slate` drops the delegation remnants

- Line 29 becomes: "Only the workspace and the three host OpenCode
  directories (configuration, data and state) SHALL be host-writable." The
  rest of the requirement stays.
- Line 114 becomes: "- **AND** the mounts and forwarded names equal those of
  the same launch without YOLO".

The scenario's remaining claim is the one that YOLO can change. Delegation
can no longer be enabled, so the dropped comparison checked nothing.

### D5. Wrapper spec edits without a `hull-core` delta

`hull-core` has no `container-session` capability, and none of its main specs
changes, so the change declares `skip_specs: true`. Each wrapper edits its
main spec directly on its branch `polish-align-wrapper-specs-followups`, as
`align-wrapper-specs` did for the wrappers' own capabilities. The `hull-core`
archive syncs nothing.

Each wrapper verifies, on its branch:

- `git diff <base> -- openspec/specs/container-session/spec.md` shows only
  the lines of D3 or D4;
- `openspec validate --specs` passes all specs;
- `openspec validate container-session --type spec --strict` passes in
  `hull-cobalt` and `hull-jade`. In `hull-slate` it reports only the existing
  `requirements[0]` warning;
- `tests.test_alignment` passes. It runs the wrapper's spec alignment against
  its manifest and exceptions, which do not cover `container-session`.

From `hull-core`, the dry runs `python3 -I tools/propagate.py ../hull-<w>
hull-ref-22 HEAD` for the six wrappers run at the `hull-core` branch, with
`hull-cobalt`, `hull-jade` and `hull-slate` on their branches. They print the
same `requirement work` lines as in Context. Their
`rendered docs` line becomes `README.md, docs/security.md,
docs/toolchains.md`, which shows that the fix reaches every wrapper at
adoption.

### D6. A dedicated case for the pre-rename prefix

`tests/test_launcher.py` `LauncherCreationTests` gains
`test_container_under_a_pre_rename_prefix_is_left_untouched`, next to the
naming cases, with two subtests:

- **Listed:** `FAKE_NAMES='my-project-0'`. The session creates `my-project-1`
  only, and no engine call names `my-project-0`.
- **Behind a failed create:** `FAKE_COLLISION='1'` with
  `FAKE_NAME_LABELS='io.prior-name.session=old-token'` and
  `io.prior-name.managed=true`, one label per line. The session tries
  `my-project-0` and then creates `my-project-1`, and exits 0. The calls that
  name `my-project-0` are only the failed create, `container exists` and the
  ownership `inspect`. None removes, stops or starts it.

In both subtests, the successful create carries exactly one `--label` under
`io.fixture-shell.`: `io.fixture-shell.session=<token>`, with a non-empty
token.

`tests/fake_podman.py` gains `FAKE_NAME_LABELS`: the labels of the container
that holds a colliding name, as `key=value` lines. When it is set, the
`inspect` of a name other than the session's own ID answers the
`{{index .Config.Labels "<key>"}}` template with that key's value. For a
missing key it prints an empty line, the zero value that Podman prints for
it. Without the setting, the fake behaves as before. `io.prior-name` is a
synthetic namespace that names no product, so `tools/legacy-names.py` passes.

`docs/launcher-contract.md` adds the case to the phase 6 "Covering tests"
paragraph, after the released-name cases (reference).

Alternatives considered:

- **The listed subtest alone.** The listing never reads labels, so it would
  not exercise "carries only pre-rename labels".
- **Reuse `foreign-session`.** It models another session under the current
  namespace, not a container without the current label.

### D7. Verification

**`hull-core`.** With the edits in the working tree, run
`python3 -I tools/select-tests.py main` and everything it prints.

- **Unit tests.** Run them through prepared scripts, one per group, each
  with its own log, a `PATH` without `/usr/local/bin`, `timeout 590` and a
  short private `HULL_TEST_TMPDIR` under the scratch directory. Run
  `test_launcher` alone. For this `virtiofs` workspace (shared memory,
  "Test storage on the macOS `virtiofs` workspace"):
  - `test_launcher` and `test_wrapper` take `TMPDIR` under
    `/hull-scratch/polish-align-wrapper-specs-followups/`;
  - `test_render_docs` and `test_alignment` take `TMPDIR` under the scratch
    directory;
  - the other selected modules take `TMPDIR` under `/hull-scratch` too. A
    failure that a run on `main` repeats is recorded as caused by the
    session, with both results.

  Subagents on a cheaper, faster model may run the groups in parallel. Every
  report is checked against its log.
- **`--wrapper` mode.** It needs `localhost/hull-core:latest`, which the
  session engine lacks (Context). The shared memory's "Runner modes in change
  sessions" asks for an unrestricted session as soon as the selector output
  is known. The Planner reports it, and the Coordinator settles it before the
  Runner starts:
  - in an unrestricted session, the Runner builds the image as "Runner
    modes" in `session-environment.md` describes, and runs the mode;
  - otherwise, the Runner records the mode as unavailable in the session,
    with its reason, and it moves to the follow-up.
- **Python 3.9.** The three selected files compile in memory in the cached
  Rocky Linux 9 image `459155a169a0`, with `--network=none`, `--read-only`
  and read-only mounts. This needs one container.
- **Checks.** `python3 -I tools/render_docs.py --check`,
  `python3 -I tools/legacy-names.py`, `git diff --check` and the branch
  privacy check.

**Mutations.** They run in a disposable clone of the branch at
`<scratch>/mutation/hull-core`, with symbolic links beside it to the six
wrapper checkouts, so that the sibling checks of D2 run. Each mutation is
applied alone, and the clone is reset before the next one:

1. In the template, restore "(no npm package is installed)". D2 must fail
   for `hull-amber`, `hull-jade` and `hull-quartz` only.
2. In the template, add `` `zsh` `` to the tool list. D2 must fail for every
   checkout on the unknown name.
3. As 2, with a `zsh` entry added to the test's map. D2 must fail for every
   checkout on the missing package.
4. In `launcher/core.sh`, drop `--env "VISUAL=nano"`. D2 must fail on the
   editor check.
5. In `launcher/core.sh`, treat an empty ownership label as the session's
   own. The collision subtest of D6 must fail.
6. In `launcher/core.sh`, skip the listing loop, so the index stays 0. The
   listed subtest of D6 must fail.
7. In `launcher/core.sh`, add a second `io.<ns>.*` label to the agent
   create. Both D6 subtests must fail on the label assertion.

Each mutation's run and result are recorded. If a mutation does not fail
as stated, the Runner fixes the test, not the mutation, and runs all seven
again.

**Wrappers.** For each of the three, on its branch, run the D5 checks,
`python3 -I ../hull-core/tools/legacy-names.py .`, `git diff --check <base>
HEAD`, a name-only diff (`openspec/specs/container-session/spec.md` and
`docs/validation.md` only) and the branch privacy check. `tests.test_alignment`
takes `TMPDIR` and `HULL_TEST_TMPDIR` under the scratch directory.

### D8. Branches, commits, changelog and records

- **Branches.** Each repository gets `polish-align-wrapper-specs-followups`,
  created from the `main` commit in Context: `hull-core` and the three
  wrappers. If a `main` has moved, the Runner stops and reports it.
- **`hull-core` commits:**
  1. "Propose polish-align-wrapper-specs-followups": the planning artifacts.
  2. "Make the security guide's tool list true for every image": the
     template, `docs/security.md`, `tests/test_render_docs.py` and
     `CHANGELOG.md`.
  3. "Test a container under a pre-rename prefix": `tests/test_launcher.py`,
     `tests/fake_podman.py` and `docs/launcher-contract.md`.
  4. "Record the polish-align-wrapper-specs-followups change":
     `docs/validation.md` and the checked boxes in `tasks.md`.
  5. "Check off polish-align-wrapper-specs-followups tasks": `tasks.md` alone,
     after the scratch removal.
- **Wrapper commits:**
  1. the spec edit, with `openspec/specs/container-session/spec.md` alone:
     "Name the agent flag in the YOLO requirement title" (`hull-cobalt`,
     `hull-jade`), or "Remove delegation remnants from container-session"
     (`hull-slate`);
  2. "Record the polish-align-wrapper-specs-followups change":
     `docs/validation.md` alone, naming commit 1.
- **`CHANGELOG.md`.** A `### Fixed` entry under `[Unreleased]`, as the
  existing documentation fixes there:

  > **Image tools in the security guide.** `docs/security.md` no longer says
  > that the image installs no npm package, which was false for agents
  > installed with npm. It says that every npm package or agent CLI an image
  > installs comes from pinned inputs, and that every session sets `EDITOR`
  > and `VISUAL` to `nano`.

  Each wrapper words the entry for itself when it adopts `hull-ref-23`. The
  test cases and the wrapper spec edits get no entry, because users see no
  change from them.
- **Wrapper record.** At the top of `docs/validation.md`:
  ``## Change: `polish-align-wrapper-specs-followups` (<date of the run>)``.
  It holds the edit, the session, the checks with their results, and the
  follow-up: the `hull-ref-23` adoption renders the new security guide.
- **`hull-core` record.** At the top of `docs/validation.md`:
  ``## Change `polish-align-wrapper-specs-followups` (<date of the run>)``.
  It holds:
  - the four items and their commits;
  - the wrapper commits and results;
  - the selector output with its `map sha256`;
  - the unit, mode, compilation and check results;
  - the seven mutations;
  - the dry-run `requirement work` and `rendered docs` lines at `main` and
    at the branch;
  - the unavailable checks and the follow-up.

  In "Change `align-wrapper-specs` (2026-12-23)", section "Archive
  (2026-12-24)", the four suggestions get one line that points to this
  record.

## Risks / Trade-offs

- [The sibling checks of D2 do not run in CI] → The reference's own subtest
  runs there. The session and release runs have the siblings, and mutation 1
  shows the check on them.
- [The tool map of D2 goes stale when the sentence names a new tool] → An
  unknown backticked tool fails the test until the map gains its package
  (mutation 2), so the map cannot fall behind silently.
- [`FAKE_NAME_LABELS` drifts from Podman's output for a missing label] → It
  prints the zero value that Podman's `index` prints. The launcher treats any
  value other than its token as foreign, so the fake value is not an edge
  case it relies on.
- [Wrapper own-capability edits have no tool check] → D5's diff, validation
  and alignment checks, and the review that `wrapper-spec-alignment` asks
  for, cover them.
- [`hull-slate`'s requirement still lists fewer host-writable paths than the
  storage classes allow] → Left out of scope (Non-Goals). The record names it
  as a candidate for the Coordinator.

## Migration Plan

None for users. Installed products change only when their wrapper adopts
`hull-ref-23`, which renders the new `docs/security.md`. To roll back before
the merge, delete the branches; after it, revert the commits.
