# Working practices

Updated: 2026-12-26

How the user wants work done, beyond the "Family workspace" block of
`AGENTS.md`.

## Scope

- **Platforms:** the family's use cases run mostly on Windows and macOS.
  - Why: the user decided it at the open items review of 2026-12-22, and does
    not want checks or features that serve no real use case.
  - How to apply: weigh a follow-up, check or candidate change by what it
    proves for Windows or macOS users. Propose dropping those that serve only
    another environment or add no information.
- **Workspaces:** Hull sessions work on workspaces prepared on the host. They
  hold no keys to clone or push, so `git clone` and `git push` in a session are
  out of scope.
  - How to apply: do not open items for clone or push defects inside a
    session. Test traps for agent sessions that clone stay in
    `session-environment.md`.
- **`bbrelay`:** an independent sibling checkout outside the Hull family:
  `tools/parity.py` never syncs it and `tools/update-inputs.json`
  `repositories.kits` does not list it. Only `bbrelay-toolchain` is a family
  kit; `bbrelay` is pinned as an upstream input.
  - Why: bbrelay is an independent project, not a family repository.
  - How to apply: do not add it to parity or the inventory repository lists;
    track its releases through the `bbrelay` input owned by the kit.

- **`gemini-api` in `hull-cobalt`:** the profile stays untested with a real
  key, and its support theoretical.
  - Why: no key is available. On 2026-12-23 the user chose to track no
    follow-up for it ("Real-account checks (2026-12-23)").
  - How to apply: list no real-key `gemini-api` check as pending in records
    or open items, also after an Antigravity update. Whoever has a key
    confirms the profile in a record or opens a defect.
- **Docker-API clients of the session engine:** nothing in the family uses
  `curl` or a Docker-API client against the session engine.
  - Why: the user dropped the `curl` runtime case on 2026-12-23 ("Host run
    follow-ups review (2026-12-23)"). The launcher reaches the engine with
    `podman --remote`, the kits' build scripts unset `DOCKER_HOST` for their
    engine commands, and `DOCKER_HOST` appears only in user-facing text.
  - How to apply: propose no check or test of a Docker-API client against the
    session engine.

## Limits

- **Planning and apply:** a request to propose a change authorizes planning
  only. Apply, archive, branch deletion and push each wait for an explicit
  request.
- **Containers:** run at most two containers at once.
  - Why: the session shares one engine with the user's other work.
  - How to apply: queue container checks, or run them serially.
- **Podman Machine:** everything inside the support VM, the macOS or Windows
  Podman Machine, may be deleted at any time.
  - How to apply: recreating the machine and restoring from the host is a
    valid fast path. Never keep anything only inside it.
- **Runner modes in change sessions:** when `tools/select-tests.py` prints
  runner modes whose images the session engine lacks, ask the user for an
  unrestricted session and build the images there.
  - Why: the user chose it on 2026-12-23 over an image-only toolchain of test
    images built in the `hull` machine. That toolchain would save only the
    builds (about 3 minutes). It would need a rebuild and `add` after each
    change to the runtime image inputs, and the library replaces an image
    only while no session engine reads it. The value of these runs is finding
    defects before the release host runs: a session `--guard` run reproduces
    the failure that `fix-non-dumpable-guard-tests` fixed 11 days after it
    was introduced ("Release `hull-ref-20`", `--guard` baseline).
  - How to apply: ask as soon as the selector output is known, because the
    network mode is chosen when the session starts. Build the images as
    "Runner modes" in `session-environment.md` describes, run the case
    selections that fit two containers, and record the rest as unavailable.
    `SessionEngineTests`, the installed-qualification cases and
    `--setup-runtime` still stop at `newuidmap`.
- **Workspace root:** never delete these items:
  - `.claude/` and `.agents/`, which hold the OpenSpec skills;
  - `.hull-mirrors.json`, which the launcher reads to enable this workspace's
    npm mirror;
  - `.bbrelay/`, the bbrelay board used by a group of sessions;
  - the root `openspec/`, with its `README.md` pointer and `config.yaml`.

## Subagent runs

- In Claude Code, use Haiku as the faster model for independent checks
  (`define-two-cycle-process`, D8).
- **Artifacts name no model:** proposals, designs, tasks and records say "a
  cheaper, faster model", never a model name.
  - Why: another agent may apply the change; the goal is to spend fewer
    tokens.
  - How to apply: name a model only in a harness-specific note of the shared
    memory, such as the Claude Code entry above.
- Give each subagent a prepared script, outside the repositories, that:
  - sets the working directory, a `PATH` without `/usr/local/bin` and
    `HULL_TEST_TMPDIR`;
  - runs with `timeout 590`;
  - writes one log per run.
- Split long suites so that each group fits a 10-minute command limit, for
  example `test_launcher` alone.
- Give each subagent its own scratch directory. Subagents that shared one
  deleted each other's files.
- Read every log yourself; a report alone is not evidence.
  - A redirect once overwrote the head of a log while the report said PASS.
  - Claude Haiku drops long `cd … &&` prefixes from commands, and may claim
    that output was cut off.
  - A Claude Haiku subagent may send a first completion notice before its
    script ends, with figures that are not in the log. On 2026-12-26 three of
    eleven runs did so, with run times and once a test count that the log
    did not hold yet. A later notice for the same task matched the log. A final
    `== script finished` marker in the script, and a prompt asking to report
    only after it, did not prevent it.
    - How to apply: take every figure from the log, only once the log holds
      its exit line. If a notice comes first, wait on the log, for example
      with an until-loop on `grep -q '^== exit'`.

## OpenSpec

- `openspec validate --strict` fails on requirement text longer than 500
  characters.
  - How to apply: keep added or modified requirement text under the limit, or
    no longer than it is on `main`. To add a rule to a requirement near the
    limit, add a new requirement instead.

## Releases and adoptions

These come in addition to `hull-core` `docs/propagation.md`.

- **Maintenance updates** (`define-two-cycle-process`, D3): commit the edits
  with their changelog entries when applicable, commit the validation record,
  then merge with `--no-ff` using `Merge <subject>`.
- **Wrapper spec deltas:** start from the wrapper's own requirement text.
  - Build each MODIFIED block with a three-way merge: the wrapper's text, the
    old reference text and the new reference text, with the product prefix and
    name substituted.
  - Resolve conflicts by applying the reference's sentence edits to the
    wrapper's wording.
  - Apply the deltas directly to the wrapper's main specs and name each
    transcribed change and capability in the adoption record
    (`define-two-cycle-process`, D4).
- **Adoption commits, in order:**
  1. "Adopt hull-ref-N";
  2. the CI-equivalent packaging dry-run on that commit;
  3. "Record the hull-ref-N adoption";
  4. the `--no-ff` merge;
  5. "Synchronize family parity" on `main`. In this commit, the wrapper's Real
     enforcement sentence links to the record commit.
- **Reference archive:** commit it on the release branch after a fast-forward
  to `main`, then merge with `--no-ff`.
- **Rendered docs:** a wrapper renders its docs with the renderer of its
  adopted tag: `render_docs.py --check --target ../<wrapper> --tag <tag>`.

## Toolchain kits

- `tools/machine_lease.py` stays byte-identical in `al2023-systemd-toolchain`
  and `docgen-toolchain`. Its style comes from docgen's `ruff format`: double
  quotes, lines of at most 120 characters.
- A smoke test run from a Git checkout never exercises the release archive.
  The release rules are in the `toolchain-releases` spec.
- The user moves code to the Windows host with Git bundles.
- Naming rules (product names, harness names, internal names) are in the
  `product-naming` spec.
