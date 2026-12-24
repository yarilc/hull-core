# reference-propagation Specification

## Purpose

Propagate each new reference tag of the shared network and setup components from this repository to the sibling wrappers through a documented procedure and a verifying tool, so that every wrapper keeps byte-identical copies, an accurate reference manifest and an unchanged history record.

## Requirements

### Requirement: Documented propagation procedure
The repository SHALL document how shared changes reach the six wrappers: when a tag is needed, how to create and adopt it, which suites to run, how to record results, and how to update the seven-row family parity table. An adoption-only exception SHALL be eligible only while the owning sibling still pins the release that created the overlap.

#### Scenario: Maintainer prepares a new reference
- **WHEN** a maintainer changes a shared file and reads the procedure
- **THEN** it states that the change needs a new annotated tag, lists the adoption steps for Claude, Codex, OpenCode, Pi, Antigravity and Rovo Dev, and names the tool that performs the mechanical part

#### Scenario: Adoption reveals a shared defect
- **WHEN** a wrapper's suites fail because of shared code during adoption
- **THEN** the procedure directs the fix to this repository under a new tag, followed by a new adoption, instead of an edit in the wrapper

#### Scenario: Amber moves off the bundled OpenSpec release
- **WHEN** a release removes `.config/openspec` from Amber's profile and launcher and Amber adopts it
- **THEN** the documented exception for that path is no longer eligible and the reference drops it from its pending-entry check in the same release

### Requirement: Verified adoption preconditions
The propagation tool SHALL refuse to change a target checkout unless:
- its git tree is clean;
- its `tests/test_reference_copy.py` names the old tag and that tag's commit in this repository;
- both tags exist here;
- every file in the target's manifest equals the old tag.

Each refusal SHALL name the failed condition and change nothing.

#### Scenario: Target has local edits
- **WHEN** the target checkout has uncommitted changes
- **THEN** the tool exits nonzero naming the dirty tree and writes nothing

#### Scenario: Target is on another reference
- **WHEN** the target's manifest names a tag or commit different from the requested old tag
- **THEN** the tool exits nonzero naming both values and writes nothing

#### Scenario: Target carries a fork
- **WHEN** a copied file in the target differs from the old tag
- **THEN** the tool exits nonzero naming the file and writes nothing

### Requirement: Exact propagation within the adopted scope
The tool SHALL compute shared files (from the new tag's `tests/test_alignment.py`) modified, added, or removed within the target's adopted scope: its manifest files, additions under adopted directories, and newly introduced shared directories. A dry run SHALL only print the plan. An applied run SHALL write files byte for byte, delete removed files, prune empty parent directories inside the target, and rewrite `REFERENCE_TAG`, `REFERENCE_COMMIT`, and manifest hashes.

#### Scenario: Dry run
- **WHEN** the tool runs without `--apply`
- **THEN** it prints the files to update, add and remove and the documents to touch, and the target is unchanged

#### Scenario: Applied adoption
- **WHEN** the tool runs with `--apply` on a valid target
- **THEN** it creates the branch `adopt-<new tag>`, the target's shared files equal the new tag, and the target's `tests/test_reference_copy.py` passes

#### Scenario: Partially adopted target
- **WHEN** a target has adopted `network/` but not yet `setup/common.py` and the new tag changes `setup/common.py`
- **THEN** the tool leaves `setup/common.py` absent and reports it as outside the adopted scope

#### Scenario: New shared directory
- **WHEN** the new tag adds the shared directory `launcher/` and the shared tests `tests/test_launcher.py` and `tests/fake_podman.py`
- **THEN** a target that adopts the old tag's shared tests receives all of them as additions

#### Scenario: Empty subdirectory pruned after file removals
- **WHEN** the new tag removes every shared file inside an adopted subdirectory (such as `setup/toolchain-catalog/` or `setup/mirror-catalog/`) and the tool runs with `--apply`
- **THEN** the tool deletes the removed files and removes any resulting empty parent directories strictly inside the target checkout
- **AND** directories that still contain other tracked or untracked files are left untouched

### Requirement: Current-state references only
An applied run SHALL replace the old tag and commit with the new ones only in non-templated current-state documents (`AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md`, and the current references of `docs/network-contract.md`; plus `README.md` only when not rendered from `docs/templates/`). It SHALL NOT change `docs/validation.md`, `CHANGELOG.md`, `todo.md` or archived OpenSpec changes, which record history.

#### Scenario: Historical record keeps the old tag
- **WHEN** the target's validation record and changelog mention the old tag
- **THEN** those files are unchanged after the applied run, while the current-state documents and network contract name the new tag

#### Scenario: Templated docs rendered instead of regex-rewritten
- **WHEN** `<new>` contains `docs/templates/README.md.tmpl` and `tools/propagate.py --apply` runs on a target checkout
- **THEN** `README.md` is generated directly from the template with `<new>` and `<new_commit>` rather than regex-rewritten by the legacy document pass, while `docs/network-contract.md` and other non-templated current-state documents keep tag rewriting

### Requirement: Verification checklist after adoption
After a run, the tool SHALL print, ready to run in the target's working session, the commands that "Checklist commands by changed component" defines, and the digest of `tools/test-areas.json`. Host unit tests SHALL run with `HULL_TEST_TMPDIR` on private storage. The tool SHALL also print the follow-up after closure, a validation-record template and a commit message. It SHALL NOT run the suites, commit, merge or push.

#### Scenario: Setup files changed
- **WHEN** the propagated files include `setup/setup.py`
- **THEN** the checklist names the target's `--setup-runtime` mode when the target offers it, and not `--setup`

#### Scenario: Two modes in one runner condition
- **WHEN** the target's `tests/run-runtime.sh` offers `--network` in a `[[ … ]]` condition joined by `||` to another mode, and the propagated files include `network/session.py`
- **THEN** the checklist names the target's `--network` mode

#### Scenario: Host unit tests carry private storage
- **WHEN** the checklist names host unit tests
- **THEN** their printed command sets `HULL_TEST_TMPDIR` to a private directory

#### Scenario: Map digest in the report
- **WHEN** the tool prints its report
- **THEN** it names the SHA-256 of the `tools/test-areas.json` the checklist came from

#### Scenario: No version-control side effects
- **WHEN** an applied run finishes
- **THEN** the target has an uncommitted working tree on `adopt-<new tag>`, and no commit, merge, tag or push was made

### Requirement: Reference runs the adoption suites before tagging
Before a new `hull-ref-N` tag is created, this repository SHALL pass in its working session every checklist mode for the shared files changed since the previous tag that the session can run, in full and without `-k` selections, and the qualification mode whenever a changed file is digested by qualification. A mode the session cannot run SHALL be recorded as unavailable with its reason. No tag SHALL be created while a mode run there fails because of the change.

#### Scenario: Qualification inputs changed
- **WHEN** a change modifies a file that qualification digests, such as the qualification records or a setup module listed as shared code
- **THEN** `bash tests/run-runtime.sh --qualification` passes in the working session before the tag is created, or is recorded as unavailable there with its reason, and the validation record shows the result

#### Scenario: Shared test fixture misses a new shared file
- **WHEN** a change adds a file to the shared code digested by qualification, and a shared runtime fixture builds an installation without it
- **THEN** the reference's qualification mode fails: in the session, the change fixes the defect before the tag; on a release host after the tag, a new change fixes it under a new tag

#### Scenario: Both native hosts
- **WHEN** the checklist for a new tag names `--network -k test_offline_session_engine_has_no_external_path` and the session can run `--network`
- **THEN** the reference runs the whole `--network` mode in the session before tagging, and on WSL and on the macOS Podman Machine after the tag as follow-up, and records each result

#### Scenario: Session without an engine
- **WHEN** the working session has no container engine and the checklist names `--network`
- **THEN** the record shows `--network` as unavailable in the session with that reason, the tag can be created, and the follow-up lists `--network` on both release hosts

#### Scenario: Procedure states the rule
- **WHEN** a maintainer reads the step that prepares a new tag in `docs/propagation.md`
- **THEN** it names the checklist that `tools/propagate.py` prints as the minimum set of reference runner modes, the qualification rule, the working session, and the runs on the two release hosts after the tag

### Requirement: The reference repository is agent-neutral
`hull-core` SHALL be the only repository that edits the shared files, holds `tools/propagate.py` and `docs/propagation.md`, and creates `hull-ref-N` tags, starting at `hull-ref-1`. The release tags created before the rename SHALL stay unchanged as history, and the tool SHALL accept one of them as the old tag of an adoption. Every agent wrapper, Claude included, SHALL adopt tags as a target of the tool.

#### Scenario: Adoption from a previous tag
- **WHEN** the tool runs from `hull-core` against a wrapper whose manifest names `hull-ref-18` and its commit
- **THEN** it resolves both from this repository and proposes the adoption of the requested new tag

#### Scenario: Claude is a target
- **WHEN** the maintainer reads the procedure or the tool's messages
- **THEN** they name `hull-core` as the reference and list Claude among the adopting wrappers

#### Scenario: First release after the rename

- **WHEN** the reference tags its first release after the rename
- **THEN** the tag is `hull-ref-1`

#### Scenario: Adoption from a release tag created before the rename

- **WHEN** the tool runs from `hull-core` against a wrapper whose manifest names a release tag created before the rename and its commit
- **THEN** it resolves both from this repository, proposes the adoption of `hull-ref-1`, and moves the manifest to `hull-ref-1`

### Requirement: Shared mechanics tests use a fixed fixture profile

The shared test set SHALL include an agent-neutral fixture profile and policy with at least two authentication methods on synthetic `.test` hosts, an approval-bypass variable and an agent-variable prefix. Shared tests that exercise the shared modules SHALL use that fixture, never the checkout's profile. Tests that launch the checkout's wrapper SHALL be per-agent, except the qualification gate, the session engine runtime cases and the common runtime cases, which SHALL use the real profile.

#### Scenario: Provider mechanics in the reference

- **WHEN** the shared suite runs in `hull-core`, whose own profile declares no authentication method
- **THEN** provider policy, proxy and setup tests still run against the fixture profile and pass

#### Scenario: Same result in every wrapper

- **WHEN** an adopting wrapper runs the shared mechanics tests
- **THEN** the module-level tests read no value from that wrapper's profile

#### Scenario: Tests that launch the wrapper

- **WHEN** a test runs the checkout's wrapper for setup entry, questionnaire or managed-launch admission
- **THEN** it lives in the per-agent `tests/test_setup_wrapper.py`, outside the shared set, because wrappers differ in mode admission

#### Scenario: Qualification gate through the wrapper

- **WHEN** the shared qualification runtime tests run `--hull-qualify` through the checkout's wrapper
- **THEN** they use the real profile and wrapper, because the gate behaves the same in every wrapper

#### Scenario: Session engine cases through the wrapper

- **WHEN** the shared session engine runtime cases run `--hull-shell` through the checkout's wrapper
- **THEN** they use the real profile, wrapper and images, because the engine behaves the same in every product

#### Scenario: Common runtime cases through the wrapper

- **WHEN** the shared common runtime cases run `--hull-shell` through the checkout's wrapper
- **THEN** they use the real profile, wrapper and image, because the launcher, setup and storage behave the same in every product

#### Scenario: Production code never loads the fixture

- **WHEN** a launcher, setup or qualification command runs outside the test suites
- **THEN** it loads only the checkout's or installation's own `agent/profile.json`; no variable or argument selects the fixture

### Requirement: Shared suite validates the real profile
The shared test set SHALL include checks of the checkout's own profile and policy: schema validity, identifier coverage, distinct variable names, and, when the profile declares authentication methods, one policy profile per method with the declared hosts. Checks that need methods SHALL be skipped with a stated reason when the profile declares none.

#### Scenario: Reference profile without methods
- **WHEN** the real-profile checks run in `hull-core`
- **THEN** schema and identifier checks pass and method-to-policy checks are reported as skipped because no authentication method is declared

#### Scenario: Agent profile with a missing policy profile
- **WHEN** a wrapper's profile declares a method whose policy profile is absent from its policy file
- **THEN** the real-profile checks fail naming the method

### Requirement: Parity table names the reference
The parity table in `docs/network-contract.md` SHALL have a row for `hull-core` and one row for each of the six wrappers: Claude, Codex, Antigravity, OpenCode, Pi and Rovo Dev. The rows SHALL be identical in every repository. The reference cell SHALL name the latest tag; each wrapper cell SHALL name its adopted tag. Real enforcement cells SHALL keep the tag each result ran at.

#### Scenario: Tag created
- **WHEN** `hull-ref-13` is created
- **THEN** the reference row names it, and each of the six wrapper rows names the tag that wrapper has adopted

#### Scenario: Results from an earlier tag
- **WHEN** a wrapper adopts a new tag, and its real enforcement cell records results from the previous tag
- **THEN** those results still name the previous tag, and results of the new tag are added beside them

### Requirement: Shared tests do not read wrapper variable names
A shared test that uses an agent wrapper's runtime harness SHALL obtain the values it needs without naming that wrapper's variables, because the shared test sees only the fixture profile while the harness uses the wrapper's own names.

#### Scenario: Guarded multiplex in an agent wrapper
- **WHEN** `bash tests/run-runtime.sh --guard` runs in a wrapper whose network runtime harness returns `<PREFIX>_EGRESS_IMAGE`
- **THEN** the shared guarded-multiplex tests find the proxy image and pass, without a `KeyError`

#### Scenario: Ambiguous harness environment
- **WHEN** a harness environment contains no entry, or more than one entry, ending in `_EGRESS_IMAGE`
- **THEN** the shared test fails with a message naming the problem

### Requirement: Shared tests run the real image with its own profile
A shared test that runs a checkout's real agent image SHALL take every property of that image's layout, such as its native home, from the checkout's real profile, not from the fixture profile.

#### Scenario: Agent writes to its home at startup
- **WHEN** `bash tests/run-runtime.sh --guard` runs in a wrapper whose agent command creates directories under its native home
- **THEN** the guarded production-container test mounts that home writable and passes

#### Scenario: Reference checkout
- **WHEN** the same test runs in `hull-core`
- **THEN** it mounts the shell profile's home and passes

### Requirement: Reference runs provider sessions through the fixture agent's launcher
The reference's network runtime tests SHALL run provider sessions through the fixture installation's own launcher, after a real provider qualification gate of that installation. The session image SHALL derive from the reference runtime image and add a synthetic agent program. No test SHALL start a provider session without the launcher.

#### Scenario: Provider session in the reference
- **WHEN** the reference's `--network` mode runs a provider case
- **THEN** the fixture installation's launcher starts the session, its gate report for that identity exists, and no harness builds the agent container's options

#### Scenario: Gate reused within a run
- **WHEN** two provider cases of one run use the same identity
- **THEN** the gate runs once, and the second case reuses its report

### Requirement: Reference covers the shared provider lifecycle
The reference's network runtime tests SHALL cover the provider lifecycle shared by every wrapper: creation recovery, signal forwarding, concurrent sessions, budgets and lifetime, and proxy cleanup. `docs/launcher-test-map.md` SHALL map each case of the wrappers' network runtime suites to the reference case that covers it, or mark it agent-specific.

#### Scenario: Lifecycle case once for every wrapper
- **WHEN** a provider lifecycle case uses only the shared launcher, session helper, proxy and guard with a localhost policy
- **THEN** it runs in the reference with the fixture profile, and the map names the wrapper cases it covers

#### Scenario: Agent-specific network case
- **WHEN** a wrapper's network runtime case depends on the agent's CLI, its TUI or native sandbox, or its real policy profiles
- **THEN** the map lists it as staying in that wrapper

### Requirement: Runtime test installations hold every qualified file
An installation that a runtime test builds for a qualification gate SHALL contain every path of the qualified shared code, except the guard, which it takes from the test's own guard build. A contract test SHALL fail, naming the path, when such an installation misses one.

#### Scenario: New file joins the qualified code
- **WHEN** a change adds a path to the qualified shared code
- **THEN** the runtime test installations copy it without a hand-written list change, and the contract tests pass

#### Scenario: Hand-written list misses a qualified file
- **WHEN** a runtime test installation omits `launcher/macos/guest.py`
- **THEN** its contract test fails naming `launcher/macos/guest.py`, before any gate runs

### Requirement: Network contract references
In `docs/network-contract.md`, an applied run SHALL replace only:
- the old tag where the reference line names it with the old commit;
- the old commit outside the parity table;
- the old tag and commit in the contract adoption cells of the target's own row and of the reference row.

The target's own row SHALL be the row labeled with the `display_name` of the target's `agent/profile.json`. The dry run SHALL report the references it will replace and the old tag and commit mentions it keeps.

#### Scenario: Parity history keeps the old tag
- **WHEN** a real enforcement cell of the target's parity table records a result as `hull-ref-34 modes passed`, and the target adopts `hull-ref-35` from `hull-ref-34`
- **THEN** that cell still names `hull-ref-34` after the applied run, while the target's and the reference's contract adoption cells name `hull-ref-35`

#### Scenario: Parity history keeps commit-pinned record links
- **WHEN** the reference row's real enforcement cell links a release record at the old tag's commit, as in `https://github.com/yarilc/hull-core/blob/<hull-ref-18 commit>/docs/validation.md#release-hull-ref-18-2026-12-15`, and the target adopts `hull-ref-19` from `hull-ref-18`
- **THEN** that link still names the `hull-ref-18` commit after the applied run
- **AND** the reference line names `hull-ref-19` with the `hull-ref-19` commit

#### Scenario: Other wrappers keep their adoption
- **WHEN** Codex adopts `hull-ref-35` from `hull-ref-28`, and the Antigravity row of its parity table reads `Adopted hull-ref-28`
- **THEN** the Antigravity row is unchanged after the applied run, and only the Codex row's contract adoption cell names `hull-ref-35`

#### Scenario: Reference line
- **WHEN** the target's network contract says that the shared components come from `hull-core` at the old tag, with its commit
- **THEN** after the applied run that line names the new tag and the new commit

#### Scenario: Dry run counts kept mentions
- **WHEN** the tool runs without `--apply` against a target whose network contract mentions the old tag or the old commit in parity history entries
- **THEN** the documents line reports the references to replace and the mentions kept in the network contract, counting kept old-tag and old-commit mentions, and the target is unchanged

### Requirement: Unreadable parity table is refused
When the target's network contract has a parity table, the tool SHALL refuse the target before writing anything if:
- its profile has no `display_name`;
- the table has no single row with that label;
- a row lacks the header's cells.

The refusal SHALL name the problem.

#### Scenario: Target without a parity row
- **WHEN** the target's network contract has a parity table without a row for its profile's `display_name`
- **THEN** the tool exits nonzero naming the missing row, and writes nothing

#### Scenario: Row with an extra cell
- **WHEN** a row of the target's parity table has more cells than the header
- **THEN** the tool exits nonzero naming the line, and writes nothing

### Requirement: Checklist of an adopted target
With `--checklist`, the tool SHALL print the checklist for a target whose manifest names the new tag and its commit. It SHALL print one line for each entry, with:
- a short name, its kind and its command;
- one line for each preparation, such as the engine image rebuild;
- one line for each manual step.

It SHALL write nothing and SHALL NOT require a clean tree. A target on another tag SHALL be refused.

#### Scenario: Runner input
- **WHEN** the tool runs with `--checklist` against a wrapper that adopted `hull-ref-36` from `hull-ref-35`
- **THEN** it prints one tab-separated line per entry, preparation and manual step, and the target is unchanged

#### Scenario: Target not yet adopted
- **WHEN** the tool runs with `--checklist` against a wrapper whose manifest names the old tag
- **THEN** it exits nonzero naming the manifest's tag, and prints no entry

### Requirement: Review warnings for listed shared files
When the range adds or removes a shared file, the plan SHALL list each line of the target's own tracked files that names a shared file of the same directory, the added or removed one included, with path and line number. Shared files, the manifest, `docs/validation.md`, `CHANGELOG.md` and the target's `openspec/` directory SHALL be excluded. The warnings SHALL NOT block a dry or an applied run.

#### Scenario: Hand-written list of engine inputs
- **WHEN** the range adds `launcher/engine/start.sh`, and the target's own `tests/test_network_runtime.py` names `launcher/engine/entrypoint.sh` on line 90
- **THEN** the dry run lists `tests/test_network_runtime.py:90` for review, and the run completes

#### Scenario: Range without additions or removals
- **WHEN** the range only modifies shared files
- **THEN** the plan lists no review warning

### Requirement: Reference changes of the range
The plan SHALL list each OpenSpec change of this repository whose directory a commit between the tags touched. For each change it SHALL give:
- its location at this checkout's `HEAD`, archived or active;
- whether it was still active at the new tag, whose main specs then lack its deltas;
- its delta spec files;
- the capabilities among them that `tools/spec-classes.json` classes as `family`, marked as not in the target.

#### Scenario: Changes archived after the tag
- **WHEN** the range from `hull-ref-35` to `hull-ref-36` holds `support-nested-systemd-containers` and `declare-engine-image-capabilities`, and both were archived later
- **THEN** the plan lists both with their archive directories and their `session-container-engine` deltas
- **AND** marks both as active at the new tag

#### Scenario: Reference-only capability
- **WHEN** a change of the range has a delta for `reference-propagation`, which `tools/spec-classes.json` classes as `family`
- **THEN** the plan marks that delta as not in the target

#### Scenario: Product capability the target lacks
- **WHEN** a change of the range has a delta for `wrapper-help`, a `product` capability that the target has no main spec for
- **THEN** the plan does not mark the delta as not in the target, and its requirement work lists the capability as missing

#### Scenario: Change still active
- **WHEN** a change of the range is still active at `HEAD`
- **THEN** the plan lists it as active

### Requirement: Adoption validation perimeter
The procedure SHALL state that a wrapper validates an adoption in its working session with the checklist's commands, which cover only its own image, profile and tests, and, for its own files changed in the adoption, the mode or cases that run them. Fixture-only shared tests SHALL NOT be rerun: the SHA-256 pin and the reference's record are their evidence. `tools/adoption-run.sh` on WSL or on the macOS Podman Machine SHALL be follow-up after closure.

#### Scenario: Maintainer reads the verification step
- **WHEN** a maintainer reads the step of `docs/propagation.md` that verifies an adoption
- **THEN** it names the working session, the narrow perimeter with the reference's record as evidence, and the runner as follow-up after closure

#### Scenario: First adoption after the perimeter changed
- **WHEN** a wrapper adopts the first release after this rule
- **THEN** its adoption narrows its own `--wrapper` mode to `tests/test_wrapper.py`, removes `--shared`, and drops the network runtime cases that `docs/launcher-test-map.md` assigns to the reference

#### Scenario: Wrapper test changed in the adoption
- **WHEN** an adoption changes the fixture setup of the wrapper's own `tests/test_network_runtime.py`
- **THEN** the validation runs at least one `--network` case that uses that setup in the session, or records it as unavailable there and lists it in the follow-up, and the record names it

#### Scenario: Wrapper used on the Mac
- **WHEN** a wrapper is used on the macOS Podman Machine and the next product release is published
- **THEN** its adoption run can run there instead of on WSL, and the release record names the host

### Requirement: Release hosts verify a tag after it is created
A release is a product release `vX.Y.Z`. Its reference is the `hull-ref` tag that every wrapper pins at its candidates. After the release tags, every mode of the full tier SHALL run without `-k` on both release hosts as follow-up, through `tools/release-run.sh` at the reference tag. The product release record SHALL record each result per host and name the tags it covers. Other tags SHALL NOT need their own host runs. New work under a new tag SHALL fix a failure caused by shared code.

#### Scenario: Host results under the tag's section
- **WHEN** `v1.3.0` has the reference `hull-ref-55` and `v1.2.0` had `hull-ref-50`
- **THEN** the follow-up runs every mode in full at `hull-ref-55` on WSL and on the macOS Podman Machine once, the record of `v1.3.0` holds both, and the pending host follow-ups of `hull-ref-51` to `hull-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and a later tag becomes the next release's reference
- **THEN** its record holds the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the macOS Podman Machine fails because of shared code
- **THEN** a planned change or a maintenance update fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a tag whose host runs wait for the next product release
- **THEN** the adoption proceeds, and its record cites that pending follow-up

#### Scenario: Runner line in the release follow-up
- **WHEN** a product release record lists its host follow-up as pending
- **THEN** it names `bash tools/release-run.sh hull-ref-N` at the release's reference tag for WSL and for the macOS Podman Machine, and the archive of each run holds the results that replace the pending entry

### Requirement: Report separates the follow-up after closure
The report SHALL list the follow-up after closure apart from the session commands: the `tools/adoption-run.sh` line for WSL or the macOS Podman Machine and every manual step. The record template SHALL have one table row per session command and list each follow-up entry as pending. The report SHALL also print the follow-up as plain bullets for `tasks.md`, without checkboxes.

#### Scenario: Windows step is follow-up
- **WHEN** the range changes a file under `launcher/windows/`
- **THEN** the Windows validation step is listed under "Follow-up after closure" with the runner line, the template's table has no row for it, and the template lists it as pending

#### Scenario: Follow-up block for the tasks
- **WHEN** the report is printed
- **THEN** it holds a "Follow-up after closure" block of plain bullets that names the runner line and each manual step, ready to paste into `tasks.md`

#### Scenario: Checklist lines for the runner
- **WHEN** the tool prints `--checklist` for an adopted target
- **THEN** each line still gives the kind, the name and the command, and a manual step keeps the kind `manual`

#### Scenario: Hosts in the runner line
- **WHEN** the report is printed for `hull-jade` from `hull-ref-21` to `hull-ref-22`
- **THEN** its runner line starts with `on WSL or the macOS Podman Machine, from hull-core: bash tools/adoption-run.sh`, followed by the wrapper checkout, `hull-ref-21` and `hull-ref-22`

### Requirement: Templated user documentation rendering
`hull-core` SHALL keep agent-neutral user documentation templates in `docs/templates/*.md.tmpl` and render `README.md` plus `docs/{linux,macos,windows,toolchains,mirrors,security}.md` from `<target>/agent/profile.json` and optional `agent/readme-notes.md`. Rendering SHALL fail on any unknown or unresolved placeholder. When `<new>` contains `docs/templates/`, `tools/propagate.py` SHALL plan and write rendered docs without copying raw templates.

#### Scenario: Reference docs match templates without drift
- **WHEN** `tools/render_docs.py --check` runs in `hull-core`
- **THEN** it verifies that `README.md` and the six guides in `docs/` match the rendered output of `docs/templates/` byte for byte and exits zero
- **AND** it exits nonzero naming any stale file when a template and its rendered file diverge

#### Scenario: Propagation renders target-specific docs from templates
- **WHEN** `tools/propagate.py` runs dry-run or `--apply` for a new tag containing `docs/templates/` against a wrapper checkout
- **THEN** dry-run lists the rendered documentation files without writing anything and `--apply` renders each template with the target's `agent/profile.json` and optional `agent/readme-notes.md`, writing exact wrapper names, variables, and allowed hosts without copying `docs/templates/` into the target
- **AND** raw templates contain no agent identifiers and rendered docs stay outside `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`

#### Scenario: Unresolved or unknown placeholder rejected
- **WHEN** a template contains an unknown or unexpanded `{{...}}` token
- **THEN** rendering fails before writing any file and reports the offending placeholder and template

#### Scenario: Legacy tags without templates keep prior behavior
- **WHEN** `tools/propagate.py` runs for a new tag that has no `docs/templates/` directory
- **THEN** it performs no template rendering and keeps its existing shared-file and document-rewriting behavior unchanged

#### Scenario: Product title and harness notice

- **WHEN** the templates render documentation for a profile that declares harness metadata
- **THEN** the README and the guides use the profile's name as their title, the README describes the product as a launcher for the harness's full name, and it states that the product is independent and not affiliated with or endorsed by the vendor
- **AND** a profile without harness metadata gets the product title and no notice

### Requirement: Legacy-name check

`hull-core` SHALL provide `tools/legacy-names.py` to scan tracked files of `hull-core` or a sibling checkout for old product names, env prefixes, options, shared variables, paths, images, pre-rename label prefixes (`io.opencode`, `io.claude`, `io.codex`, `io.antigravity`, `io.pi`), `*_RUNTIME_TESTS` variables, and release tag prefixes, exiting nonzero naming each file and line. `tests/test_alignment.py` SHALL also check neutral `HULL_` prefix collisions and `hull-egress-guard` references.

#### Scenario: History is not scanned

- **WHEN** an old name appears only in `openspec/changes/` (archived and active planning), `docs/validation.md`, a released section of `CHANGELOG.md`, the parity table of `docs/network-contract.md`, or `tools/legacy-names.py` and its tests
- **THEN** the tool does not report it

#### Scenario: Deliberate citation

- **WHEN** an old name appears in a file and form that the tool lists as a deliberate citation, such as the requirement and the launcher test that give the old option prefix no meaning
- **THEN** the tool does not report it, and the same name elsewhere in that file is still reported

#### Scenario: Old name in a current file

- **WHEN** a tracked current-state file of the checked checkout names `SANDBOX_CONTAINER_NETWORK`, `--container-setup`, `/opt/sandbox-egress`, `io.opencode`, or `OPENCODE_RUNTIME_TESTS`
- **THEN** the tool exits nonzero and names the file, the line and the old name

#### Scenario: Neutral HULL_ prefix collision caught by alignment tests

- **WHEN** a shared file introduces a neutral `HULL_` variable whose prefix collides with a wrapper's `HULL_<NAME>_` namespace
- **THEN** `tests/test_alignment.py` detects and fails on the collision

#### Scenario: Adoption checklist

- **WHEN** `tools/propagate.py --checklist` prints the validation commands of an adopted target
- **THEN** they include the legacy-name check of that target

### Requirement: Checklist commands for each changed component

The checklist SHALL name the host unit tests of the reference copy, the alignment and the agent profile, which read the target's real profile. For the changed files it SHALL add what `tools/test-areas.json` selects, limited to the map's wrapper modes that the target's runner offers, including the modes of each changed shared test module and of the target's test modules that import it. It SHALL name each command once, and drop a `-k` selection of a mode it already names in full.

#### Scenario: Launcher core changed

- **WHEN** the range changes `launcher/core.sh`
- **THEN** the checklist names `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network`

#### Scenario: Setup module run by the launcher changed

- **WHEN** the range changes `setup/toolchains.py`
- **THEN** the checklist names `--setup-runtime` and `--wrapper`, and not `--setup`

#### Scenario: Session code changed

- **WHEN** the range changes `network/session.py`
- **THEN** the checklist names `--network` and `--qualification`, and not `--guard`

#### Scenario: Fixture-only modes stay in the reference

- **WHEN** the range changes `network/mux.py`, and the target's runner offers `--shared`, `--mux` and `--guard`
- **THEN** the checklist names the default runtime mode and `--network`, and names neither `--shared`, `--mux` nor `--guard`

#### Scenario: Engine inputs changed in a target with the engine cases

- **WHEN** the range changes `setup/engine.py` or a file under `launcher/engine/`, and the target's `tests/test_runtime.py` imports the shared `SessionEngineTests` or defines its own, and its `tests/test_network_runtime.py` defines `test_offline_session_engine_has_no_external_path`
- **THEN** the checklist names `bash tests/run-runtime.sh -k SessionEngineTests` and `bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path`, unless it names the full mode

#### Scenario: Engine inputs changed in a target without the engine cases

- **WHEN** the range changes `launcher/engine/Containerfile`, and the target's tests neither import nor define those cases
- **THEN** the checklist names the full default runtime mode and the full `--network` mode

#### Scenario: Shared engine cases changed

- **WHEN** the range changes `tests/engine_runtime_cases.py`, and the target's `tests/test_runtime.py` imports it
- **THEN** the checklist names the full default runtime mode, the mode that runs `tests/test_runtime.py`

#### Scenario: Shared common runtime cases changed

- **WHEN** the range changes `tests/common_runtime_cases.py`, and the target's `tests/test_runtime.py` imports it
- **THEN** the checklist names the full default runtime mode, the mode that runs `tests/test_runtime.py`

#### Scenario: Qualified file changed

- **WHEN** the range changes a file listed in the new tag's `SHARED_CODE`, such as `network/session.py`
- **THEN** the checklist names `--qualification`

#### Scenario: Shared test module without a runner mode

- **WHEN** the range changes `tests/test_engine.py` and `tests/test_toolchains.py`
- **THEN** the checklist's host unit command lists only `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

#### Scenario: Shared test helper changed

- **WHEN** the range changes `tests/fake_podman.py`, and the target's `tests/test_launcher.py` names it
- **THEN** the checklist names `--wrapper`, the mode that runs `tests/test_launcher.py`

#### Scenario: Windows files changed

- **WHEN** the range changes a file under `launcher/windows/`
- **THEN** the checklist names a manual step: `tools/windows-validate.ps1` on a Windows host

#### Scenario: File the map does not cover

- **WHEN** the range changes a shared file that no area of the map covers
- **THEN** the checklist names every wrapper mode the target's runner offers, and the report names the file

#### Scenario: Claude's adoption of hull-ref-36

- **WHEN** the checklist is computed for `hull-amber` from `hull-ref-35` to `hull-ref-36`
- **THEN** it names, in order, the host unit tests of `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`, `tests.test_image_pins` and `tests.test_setup_wrapper`, then `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network` in full

### Requirement: Checklist runs the target's own unit modules for changed shared files
The checklist's host unit command SHALL also name each unit module that `tools/test-areas.json` names for a changed file, when the target has that module, the module is not in the release's shared inventory, and no mode of the map runs it. These modules follow the three that read the target's profile, in the map's order, each named once.

#### Scenario: Shared recipe checked by the target's own test
- **WHEN** the range changes `network/guard-build.Containerfile`, and the target has its own `tests/test_image_pins.py`
- **THEN** the checklist's host unit command lists `tests.test_image_pins` after `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

#### Scenario: Shared module named by the map
- **WHEN** the range changes `network/guard-build.Containerfile`, whose area also names the shared `test_guard` and `test_setup`
- **THEN** the host unit command lists neither `tests.test_guard` nor `tests.test_setup`

#### Scenario: Own module that a mode runs
- **WHEN** the range changes `launcher/core.sh`, whose area names `test_wrapper`, and the map runs `test_wrapper` through `--wrapper`
- **THEN** the host unit command does not list `tests.test_wrapper`, and the checklist names `--wrapper`

#### Scenario: Target without the module
- **WHEN** the range changes `network/Containerfile`, and the target has no `tests/test_image_pins.py`
- **THEN** the host unit command lists only `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

### Requirement: Adopted manifest names the reference
An applied run SHALL make the target's `tests/test_reference_copy.py` name the repository the tool runs from: the sibling checkout path it compares against, its docstring and its skip message. The dry run SHALL report this manifest change. A manifest that already names the reference SHALL be left as it is.

#### Scenario: Manifest written while hull-amber held the role
- **WHEN** the tool applies a new tag from `hull-core` to a wrapper whose manifest names `hull-amber` as its sibling
- **THEN** the manifest names `hull-core` in its sibling path, docstring and skip message, and its sibling check compares against the `hull-core` checkout

#### Scenario: Sibling check after adoption
- **WHEN** the adopted wrapper's reference-copy test runs next to a `hull-core` checkout that has the new tag
- **THEN** the sibling check runs against that tag instead of being skipped

### Requirement: Propagation rollback and mode-only diff preservation
`tools/propagate.py` SHALL treat mode-only changes (`100644` ↔ `100755`) on adopted shared files as modifications to propagate, and `apply()` SHALL roll back modified/added files and remove the temporary `adopt-<new>` branch if an error occurs mid-propagation so the target checkout remains clean on its original branch.

#### Scenario: Mode-only change in reference tag
- **WHEN** a shared file changes only its Git mode from `100644` to `100755` between `<old>` and `<new>`
- **THEN** `propagate.py` includes it in `modified` and applies the new mode to the target

#### Scenario: Failure during apply rolls back target checkout
- **WHEN** an exception occurs after `propagate.py --apply` creates `adopt-<new>` and writes partial files
- **THEN** `apply()` restores tracked files, removes newly created files, switches back to the original branch, and deletes `adopt-<new>` before raising `PropagationError`

### Requirement: Propagate shared GitHub workflows and release packager
`SHARED_DIRECTORIES` in `tests/test_alignment.py` (and wrapper `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`) SHALL include `.github` so shared CI workflows and release packaging propagate byte-for-byte via `hull-ref-N` tags while `VERSION` and `CHANGELOG.md` remain per-repository.

#### Scenario: Reference tag propagates .github while keeping VERSION per-wrapper
- **WHEN** `tools/propagate.py --apply` adopts `hull-ref-6` into a wrapper repository
- **THEN** `.github/` files are copied byte-for-byte into the wrapper's manifest while `VERSION` and `CHANGELOG.md` stay independent per wrapper

### Requirement: Each shared change is tagged when it merges
Shared work SHALL be tagged once per working session. Shared work is a planned change or a maintenance update of this repository that modifies, adds or removes a file of the shared inventory. The tag `hull-ref-N` goes on the last merge commit into `main` of that work in the session, after the reference's runs before tagging. The work's own `docs/validation.md` record SHALL name the tag, with no separate release section. Work that touches no shared file SHALL create no tag.

#### Scenario: Shared update merged
- **WHEN** a maintenance update moves the proxy base under `network/` and merges into `main`
- **THEN** its merge commit gets the next `hull-ref` tag, and the update's record names the tag and the modes run before tagging

#### Scenario: Two pieces of shared work in one session
- **WHEN** a planned change and a maintenance update that both touch `setup/` merge in one session
- **THEN** one tag on the later merge commit covers both, and both records name it

#### Scenario: Work outside the shared inventory
- **WHEN** a change modifies only `tools/` and `docs/`
- **THEN** no tag is created, and the wrappers have nothing to adopt

### Requirement: Adoptions are maintenance updates
A wrapper SHALL adopt each new `hull-ref` tag in the continuous cycle as a maintenance update, with no OpenSpec change. The adoption SHALL bring the wrapper's product capabilities to the reference's main specs at the new tag, with the wrapper's names and its declared exceptions. The wrapper check SHALL pass before the adoption merges. An adoption that needs a design decision of its own in the wrapper SHALL be a planned change in that wrapper.

#### Scenario: Range with a delta for a wrapper capability
- **WHEN** the plan lists `session-container-engine` "Nested containers have no default task limit" as missing, marked `range`
- **THEN** the adoption branch adds it to the wrapper's main spec with the wrapper's names, and its record names the reference change

#### Scenario: Reference-only capability
- **WHEN** a reference change of the range has a delta marked `[not in target]`
- **THEN** the adoption leaves the wrapper's specs unchanged for that capability

#### Scenario: Change archived after the tag
- **WHEN** a change of the range was still active at the new tag, so the tag's main specs lack its delta
- **THEN** the adoption does not transcribe that delta, and the requirement reaches the wrapper with the first tag whose main specs hold it

#### Scenario: Variant made stale
- **WHEN** the new tag modifies a requirement that the wrapper declares as a `variant`
- **THEN** the adoption reviews the wrapper's text against the new reference text. It either updates the entry's digest and reason, or takes the reference text and removes the entry

#### Scenario: Adoption that needs a decision
- **WHEN** an adopted tag removes a hook whose replacement in the wrapper has more than one reasonable form
- **THEN** the wrapper opens a planned change for the adoption, and the tag is adopted through it

### Requirement: Applied run writes the requirement manifest
An applied run SHALL write the target's `openspec/reference-requirements.json` from the reference's main specs and `tools/spec-classes.json` at the new tag. A failed run SHALL restore or remove it with the other written files. The tool SHALL refuse a target whose manifest differs from what the old tag gives. A target with no manifest SHALL be accepted only when the old tag has no `tools/spec-classes.json`.

#### Scenario: First adoption with the check
- **WHEN** a wrapper that pins `hull-ref-22`, which has no capability classes, adopts `hull-ref-23` with `--apply`
- **THEN** the tool accepts the target without a manifest, and writes one that names `hull-ref-23`

#### Scenario: Hand-edited manifest
- **WHEN** a digest in the target's manifest differs from the digest of that requirement at the old tag
- **THEN** the tool exits nonzero, names the capability and the requirement, and writes nothing

#### Scenario: Failure after the manifest was written
- **WHEN** an applied run fails after it wrote the manifest
- **THEN** the rollback leaves the manifest as it was before the run, or removes it if the run created it

### Requirement: Plan lists the requirement work
The plan SHALL list each departure that the wrapper check would report against the new tag, with its capability, requirement and kind of departure. Each item SHALL be marked `range` when the reference's text of that requirement differs between the two tags, and `before` otherwise. When nothing would be reported, the plan SHALL say so.

#### Scenario: Requirement added in the range
- **WHEN** the range adds `session-container-engine` "Nested containers have no default task limit", which the target lacks
- **THEN** the plan lists it as missing, marked `range`

#### Scenario: Departure older than the range
- **WHEN** the target's `network-egress` text of a requirement differs from the reference at both tags, and no exception covers it
- **THEN** the plan lists it as different, marked `before`

#### Scenario: Exception made stale by the range
- **WHEN** the range modifies a requirement that the target declares as a `variant`
- **THEN** the plan lists the entry as stale, marked `range`

### Requirement: A new tag leaves the wrappers no older requirement work
Before a new `hull-ref-N` tag is created, the dry-run plan of each wrapper, from the tag it pins to the commit to tag, SHALL list no requirement work marked `before`. Each such item SHALL be resolved in the wrapper, by its text or by a reviewed exception, before the tag. Items marked `range` SHALL stay for the adoption, which transcribes them with the code they describe.

#### Scenario: Older departure found before the tag
- **WHEN** `hull-jade`'s plan to the candidate commit lists `container-setup` "Release tags on reused images" as different, marked `before`
- **THEN** the tag waits until `hull-jade` carries the reference's text or declares a reviewed `variant`

#### Scenario: Only range work
- **WHEN** every wrapper's plan to the candidate commit lists only `range` items, such as `session-container-engine` "Nested containers have no default task limit"
- **THEN** the tag can be created, and each adoption transcribes those items with the shared code that implements them

#### Scenario: Procedure states the step
- **WHEN** a maintainer reads the steps that prepare a new tag in `docs/propagation.md`
- **THEN** they name the dry run for each wrapper against the commit to tag, and the rule for `before` and `range` items

### Requirement: Shared session engine runtime cases
The session engine runtime cases SHALL be one shared set that every product's `tests/test_runtime.py` imports, so that its default runner mode and `-k SessionEngineTests` run them against the product's own image. The cases SHALL take the entry script, the variable names and the images from the checkout's real profile, and their samples from shared pins and recipes. A product SHALL NOT define session engine runtime cases of its own.

#### Scenario: Same cases in every product
- **WHEN** `bash tests/run-runtime.sh -k SessionEngineTests` runs in `hull-amber`
- **THEN** the shared cases run through `hull-amber.sh`, with the `HULL_AMBER_` variables and the `localhost/hull-amber` and `localhost/hull-amber-engine` images
- **AND** the same command in `hull-core` runs the same cases through `hull-core.sh`

#### Scenario: Product that had no engine cases
- **WHEN** `hull-opal` has adopted the tag that shares the cases, and its default runner mode runs
- **THEN** the shared session engine cases run against the `hull-opal` image

#### Scenario: Systemd sample in a wrapper
- **WHEN** a wrapper's systemd case runs without `HULL_TEST_SYSTEMD_SAMPLE`
- **THEN** it builds its sample offline from the shared recipe of the host's architecture, as the reference's case does

#### Scenario: Harness settings are neutral
- **WHEN** the shared cases choose their state root and samples
- **THEN** they read only `HULL_TEST_STATE_ROOT`, `HULL_TEST_ENGINE_SAMPLE`, `HULL_TEST_SYSTEMD_SAMPLE` and the variables that the checkout's profile names

#### Scenario: Product defines its own engine class
- **WHEN** a product's `tests/test_runtime.py` defines a class named `SessionEngineTests`, or does not import the shared one
- **THEN** the alignment checkout check fails and names `tests/test_runtime.py`

### Requirement: Plan names the engine case migration
The adoption plan SHALL print a `migration:` line while the target's `tests/test_runtime.py` defines its own `SessionEngineTests` or does not import the shared one. It SHALL print another while the target's `tests/run-runtime.sh` does not pass `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` to the tests. Each line SHALL name the file and the edit.

#### Scenario: Wrapper with its own engine class
- **WHEN** the plan runs for `hull-amber`, whose `tests/test_runtime.py` defines `SessionEngineTests`
- **THEN** it prints a `migration:` line that names `tests/test_runtime.py` and the import that replaces the class

#### Scenario: Wrapper without engine cases or sample overrides
- **WHEN** the plan runs for `hull-opal`, whose `tests/test_runtime.py` has no engine cases and whose runner passes no sample override
- **THEN** it prints one `migration:` line for `tests/test_runtime.py` and one for `tests/run-runtime.sh`

#### Scenario: Migrated wrapper
- **WHEN** the target's `tests/test_runtime.py` imports the shared class and defines none, and its runner passes both overrides
- **THEN** the plan prints no engine case migration line

### Requirement: Runtime case map

`docs/launcher-test-map.md` SHALL classify every case of the `RuntimeTests` classes in the reference's and the six wrappers' `tests/test_runtime.py`, as measured before the move to the shared runtime cases. Each row SHALL list the repositories that hold the case, give its class (`shared`, `shared (profile)`, `image` or `agent`), its outcome and the shared case that runs the same behavior, if one does. The section SHALL name the commit at which each repository was measured.

#### Scenario: Shared behavior under several names

- **WHEN** two wrappers test the same shared launcher behavior under different case names
- **THEN** each name has its own row, and both rows name the same reference case

#### Scenario: Expectations from the profile

- **WHEN** a case tests shared behavior whose expected paths come from profile values, such as the shared directories or the storage classes
- **THEN** its row classes it `shared (profile)`

#### Scenario: Case of the wrapper's own image

- **WHEN** a case checks a package, the entrypoint or the build context of the repository's own image
- **THEN** its row classes it `image`

#### Scenario: Agent case

- **WHEN** a case runs the agent's CLI, its authentication or its own state
- **THEN** its row classes it `agent`

#### Scenario: Wrapper case that moves

- **WHEN** a wrapper case tests shared behavior that a `CommonRuntimeTests` case runs
- **THEN** its row gives the outcome `dropped` and names that case, and an assertion the shared case lacked is listed as folded in

#### Scenario: Wrapper case that stays

- **WHEN** a wrapper case checks the wrapper's own image or agent
- **THEN** its row gives the outcome `kept`, and the adoption keeps the case in the wrapper's `RuntimeTests`

### Requirement: Shared common runtime cases

The runtime cases of shared launcher, setup and storage behavior SHALL be one shared set, `CommonRuntimeTests`, that every product's `tests/test_runtime.py` imports, so that its default runner mode runs them against the product's own image. The cases SHALL take the entry script, the variable names, the image and every expected path from the checkout's real profile. A product's own `RuntimeTests` SHALL hold only cases of its own image or agent.

#### Scenario: Same cases in every product

- **WHEN** `bash tests/run-runtime.sh -k CommonRuntimeTests` runs in `hull-amber`
- **THEN** the shared cases run through `hull-amber.sh`, with the `HULL_AMBER_` variables and the `localhost/hull-amber` image
- **AND** the same command in `hull-core` runs the same cases through `hull-core.sh`

#### Scenario: Temporary storage follows the profile

- **WHEN** the shared temporary storage case runs in `hull-slate`, whose profile sets `native.exec_tmp`
- **THEN** it expects an executable `/tmp`, and in `hull-core` the same case expects a `noexec` `/tmp`

#### Scenario: Profile without the value a case needs

- **WHEN** a shared case checks the profile's guest cache and scratch directories, and the profile declares none
- **THEN** the case is skipped with a reason that names the missing profile value

#### Scenario: Harness settings are neutral

- **WHEN** the shared cases choose their state root and workspace root
- **THEN** they read only `HULL_RUNTIME_TESTS`, `HULL_TEST_STATE_ROOT`, `CONTAINER_HOST`, `XDG_RUNTIME_DIR` and the variables that the checkout's profile names

#### Scenario: Reference image cases stay in the reference

- **WHEN** the default runner mode runs in `hull-core`
- **THEN** its own `RuntimeTests` check the build context, the image smoke script and the Bash entrypoint, and the shared cases name no agent command

#### Scenario: Product defines its own common class

- **WHEN** a product's `tests/test_runtime.py` defines a class named `CommonRuntimeTests`, or does not import the shared one
- **THEN** the alignment checkout check fails and names `tests/test_runtime.py`

### Requirement: Plan names the common runtime case migration

The adoption plan SHALL print a `migration:` line while the target's `tests/test_runtime.py` does not import the shared `CommonRuntimeTests` or defines its own. The line SHALL name the file, the import, and the adoption section that lists the cases to remove and the cases to keep.

#### Scenario: Wrapper without the shared runtime cases

- **WHEN** the plan runs for `hull-jade`, whose `tests/test_runtime.py` does not import `CommonRuntimeTests`
- **THEN** it prints a `migration:` line that names `tests/test_runtime.py` and the import

#### Scenario: Wrapper with its own common class

- **WHEN** the target's `tests/test_runtime.py` imports `CommonRuntimeTests` and also defines a class of that name
- **THEN** the plan prints the same `migration:` line

#### Scenario: Migrated wrapper

- **WHEN** the target's `tests/test_runtime.py` imports `CommonRuntimeTests` at module level and defines none
- **THEN** the plan prints no common runtime case migration line

#### Scenario: Plan and checkout check agree

- **WHEN** the plan and the alignment checkout check read the same `tests/test_runtime.py`
- **THEN** the plan prints the migration line exactly when the check reports a problem
