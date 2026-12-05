# Spec Delta

## MODIFIED Requirements

### Requirement: Documented propagation procedure
The repository SHALL document how a change to the shared components reaches the other wrappers: when a new `hull-ref-N` tag is needed, how to create it, how to adopt it in each wrapper, which suites to run, how to record the results, and how to update the five-wrapper parity table. A defect found during adoption SHALL be fixed in this repository first and published under a new tag; the other wrappers SHALL NOT carry a fork.

#### Scenario: Maintainer prepares a new reference
- **WHEN** a maintainer changes a shared file and reads the procedure
- **THEN** it states that the change needs a new annotated tag, lists the adoption steps for Claude, Codex, OpenCode, Pi and Antigravity, and names the tool that performs the mechanical part

#### Scenario: Adoption reveals a shared defect
- **WHEN** a wrapper's suites fail because of shared code during adoption
- **THEN** the procedure directs the fix to this repository under a new tag, followed by a new adoption, instead of an edit in the wrapper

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
- **THEN** the reference's qualification mode fails: in the session, the change fixes the defect before the tag; on a native host after the tag, a new change fixes it under a new tag

#### Scenario: Both native hosts
- **WHEN** the checklist for a new tag names `--network -k test_offline_session_engine_has_no_external_path` and the session can run `--network`
- **THEN** the reference runs the whole `--network` mode in the session before tagging, and on WSL and on the native Linux host after the tag as follow-up, and records each result

#### Scenario: Session without an engine
- **WHEN** the working session has no container engine and the checklist names `--network`
- **THEN** the record shows `--network` as unavailable in the session with that reason, the tag can be created, and the follow-up lists `--network` on both native hosts

#### Scenario: Procedure states the rule
- **WHEN** a maintainer reads the step that prepares a new tag in `docs/propagation.md`
- **THEN** it names the checklist that `tools/propagate.py` prints as the minimum set of reference runner modes, the qualification rule, the working session, and the runs on the two native hosts after the tag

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
The shared test set SHALL include an agent-neutral fixture profile and policy with at least two authentication methods on synthetic `.test` hosts, an approval-bypass variable and an agent-variable prefix. Shared tests that exercise the shared modules SHALL use that fixture, never the checkout's profile. Tests that launch the checkout's wrapper SHALL be per-agent, except the qualification gate, which SHALL use the real profile.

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
The parity table in `docs/network-contract.md` SHALL have a row for `hull-core` and one row for each wrapper, Claude included, identical in every repository. Its contract adoption cell SHALL read `Reference (hull-ref-N, ...)` with the latest tag in the reference row, and `Adopted hull-ref-N: ...` with the adopted tag in each wrapper row. The real enforcement cells SHALL name the tag each result ran at, and keep it when a later tag is adopted.

#### Scenario: Tag created
- **WHEN** `hull-ref-19` is created
- **THEN** the reference row names it, and each wrapper row names the tag that wrapper has adopted

#### Scenario: Results from an earlier tag
- **WHEN** a wrapper adopts a new tag, and its real enforcement cell records results from the previous tag
- **THEN** those results still name the previous tag, and results of the new tag are added beside them

### Requirement: Shared tests run the real image with its own profile
A shared test that runs a checkout's real agent image SHALL take every property of that image's layout, such as its native home, from the checkout's real profile, not from the fixture profile.

#### Scenario: Agent writes to its home at startup
- **WHEN** `bash tests/run-runtime.sh --guard` runs in a wrapper whose agent command creates directories under its native home
- **THEN** the guarded production-container test mounts that home writable and passes

#### Scenario: Reference checkout
- **WHEN** the same test runs in `hull-core`
- **THEN** it mounts the shell profile's home and passes

### Requirement: Network contract references
In `docs/network-contract.md`, an applied run SHALL replace only:
- the old tag where the reference line names it with the old commit;
- the old commit wherever it appears;
- the old tag in the parity table's contract adoption cell of the target's own row and of the reference row.

The target's own row SHALL be the row labeled with the `display_name` of the target's `agent/profile.json`. The dry run SHALL report the references it will replace and the old-tag mentions it keeps.

#### Scenario: Parity history keeps the old tag
- **WHEN** a real enforcement cell of the target's parity table records a result as `hull-ref-34 modes passed`, and the target adopts `hull-ref-35` from `hull-ref-34`
- **THEN** that cell still names `hull-ref-34` after the applied run, while the target's and the reference's contract adoption cells name `hull-ref-35`

#### Scenario: Other wrappers keep their adoption
- **WHEN** Codex adopts `hull-ref-35` from `hull-ref-28`, and the Antigravity row of its parity table reads `Adopted hull-ref-28`
- **THEN** the Antigravity row is unchanged after the applied run, and only the Codex row's contract adoption cell names `hull-ref-35`

#### Scenario: Reference line
- **WHEN** the target's network contract says that the shared components come from `hull-core` at the old tag, with its commit
- **THEN** after the applied run that line names the new tag and the new commit

#### Scenario: Dry run counts kept mentions
- **WHEN** the tool runs without `--apply` against a target whose network contract mentions the old tag in history entries
- **THEN** the documents line reports the references to replace and the mentions kept in the network contract, and the target is unchanged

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

### Requirement: Reference changes of the range
The plan SHALL list each OpenSpec change of this repository whose directory a commit between the tags touched. For each change it SHALL give:
- its location at this checkout's `HEAD`, archived or active;
- its delta spec files;
- the capabilities among them that have no main spec in the target.

#### Scenario: Changes archived after the tag
- **WHEN** the range from `hull-ref-35` to `hull-ref-36` holds `support-nested-systemd-containers` and `declare-engine-image-capabilities`, and both were archived later
- **THEN** the plan lists both with their archive directories and their `session-container-engine` deltas

#### Scenario: Reference-only capability
- **WHEN** a change of the range has a delta for `reference-propagation`, which the target has no main spec for
- **THEN** the plan marks that delta as not in the target

#### Scenario: Change still active
- **WHEN** a change of the range is still active at `HEAD`
- **THEN** the plan lists it as active

### Requirement: Native hosts verify a tag after it is created
A release is the reference tag that the operator picks for the wrappers' next adoption. After a release tag, every mode of the full tier SHALL run without `-k` on WSL and on a native Linux host as follow-up, and the release's section SHALL record each result per host and name the tags it covers. Tags between releases SHALL NOT need their own host runs. A failure caused by shared code SHALL be fixed by a new change under a new tag.

#### Scenario: Host results under the tag's section
- **WHEN** `hull-ref-55` is a release after `hull-ref-50`
- **THEN** the follow-up runs every mode in full on WSL and on the native Linux host once, its section records both, and the pending host follow-ups of `hull-ref-51` to `hull-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and the operator does not pick it for an adoption
- **THEN** its section records the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the native Linux host fails because of shared code
- **THEN** a new reference change fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a release whose follow-up runs are still pending
- **THEN** the adoption proceeds, and its record cites the release's pending follow-up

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

## ADDED Requirements

### Requirement: Legacy-name check

`hull-core` SHALL provide `tools/legacy-names.py`. It SHALL scan the tracked files of `hull-core` or of a sibling checkout for the family's old product names, environment prefixes, options, shared variables, paths, images and release tag prefix, and SHALL exit nonzero naming each file and line it finds. The reference's unit tests SHALL run it on `hull-core`, and the adoption checklist SHALL run it on the target.

#### Scenario: History is not scanned

- **WHEN** an old name appears only in `openspec/changes/` (archived and active planning), `docs/validation.md`, a released section of `CHANGELOG.md`, the parity table of `docs/network-contract.md`, or `tools/legacy-names.py` and its tests
- **THEN** the tool does not report it

#### Scenario: Deliberate citation

- **WHEN** an old name appears in a file and form that the tool lists as a deliberate citation, such as the requirement and the launcher test that give the old option prefix no meaning
- **THEN** the tool does not report it, and the same name elsewhere in that file is still reported

#### Scenario: Old name in a current file

- **WHEN** a tracked current-state file of the checked checkout names `SANDBOX_CONTAINER_NETWORK`, `--container-setup` or `/opt/sandbox-egress`
- **THEN** the tool exits nonzero and names the file, the line and the old name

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
- **WHEN** the range changes `setup/engine.py` or a file under `launcher/engine/`, and the target's `tests/test_runtime.py` defines `SessionEngineTests` and its `tests/test_network_runtime.py` defines `test_offline_session_engine_has_no_external_path`
- **THEN** the checklist names `bash tests/run-runtime.sh -k SessionEngineTests` and `bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path`, unless it names the full mode

#### Scenario: Engine inputs changed in a target without the engine cases
- **WHEN** the range changes `launcher/engine/Containerfile`, and the target's tests do not define those cases
- **THEN** the checklist names the full default runtime mode and the full `--network` mode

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
- **THEN** it names, in order, the host unit tests of `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`, then `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network` in full

### Requirement: Adopted manifest names the reference
An applied run SHALL make the target's `tests/test_reference_copy.py` name the repository the tool runs from: the sibling checkout path it compares against, its docstring and its skip message. The dry run SHALL report this manifest change. A manifest that already names the reference SHALL be left as it is.

#### Scenario: Manifest written while hull-amber held the role
- **WHEN** the tool applies a new tag from `hull-core` to a wrapper whose manifest names `hull-amber` as its sibling
- **THEN** the manifest names `hull-core` in its sibling path, docstring and skip message, and its sibling check compares against the `hull-core` checkout

#### Scenario: Sibling check after adoption
- **WHEN** the adopted wrapper's reference-copy test runs next to a `hull-core` checkout that has the new tag
- **THEN** the sibling check runs against that tag instead of being skipped

## REMOVED Requirements

### Requirement: Checklist commands by changed component

**Reason**: One of its scenario titles names an old identifier, and a MODIFIED requirement cannot rename a scenario; the requirement returns under a new name with the renamed scenarios.

**Migration**: None. The added requirement "Checklist commands for each changed component" keeps the same behavior under the hull names.

### Requirement: Adopted manifest names the reference repository

**Reason**: One of its scenario titles names an old identifier, and a MODIFIED requirement cannot rename a scenario; the requirement returns under a new name with the renamed scenarios.

**Migration**: None. The added requirement "Adopted manifest names the reference" keeps the same behavior under the hull names.
