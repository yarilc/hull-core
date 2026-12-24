# Design

## Context

- **The check exists.** `check-wrapper-spec-alignment` is merged and archived. Its tools:
  - `tests/spec_alignment.py` normalizes and digests requirement blocks;
  - `tools/parity.py check specs` compares each wrapper with the reference at the tag the wrapper pins;
  - the dry-run plan of `tools/propagate.py` lists the requirement work against any target commit, `HEAD` included. It marks each item `range` or `before`.
- **No wrapper has a manifest or an exception file yet.** The manifest arrives with the `hull-ref-23` adoption, whose `--apply` writes it. Until then, the wrapper's own CI does not run the spec check.
- **The work is large.** On 2026-12-23, against `hull-core` `a3d68cd`, the plans list 1051 `before` items: 485 different, 320 missing, 210 extra and 36 missing capabilities. Each wrapper also has 2 `range` items. `hull-opal` has 18 `before` items. The other five have between 123 and 244.
- **The wrappers' own capabilities overlap the product ones.**
  - `hull-jade`'s `container-session` has 29 requirements; most restate `container-launcher`, which `hull-jade` lacks.
  - `container-session` in `hull-cobalt`, `hull-quartz` and `hull-slate` restates `container-launcher` requirements as well. Examples are "Optional session lifetime limit" and "Restricted launches require current local qualification".
  - `hull-amber` has no capability of its own.
- **Most product behavior comes from shared code.** That code is copied unchanged from the reference: `network/`, `setup/`, `launcher/` and the shared tests. Per-wrapper files hold the rest: `agent/`, the `Containerfile`, `help/`, `README.md` and the end-to-end tests.
- **No wrapper test reads its own specs.** `test_release_packaging` writes synthetic specs, and the release payload excludes `openspec/`.
- **OpenSpec deltas cannot change a Purpose.** The archive keeps the main spec's Purpose and warns.

## Goals / Non-Goals

**Goals:**
- Each wrapper's dry-run plan to the reference's `main` lists no `before` item. Its `range` items come only from changes other than this one.
- Reference product texts that are false for wrappers only because the reference is a shell become agent-neutral.
- Each wrapper's own capabilities hold only its agent's rules.
- Every departure that remains is declared with its reason and the digest of the reviewed reference text.
- Prevention: a tag gate, and the two rules in `wrapper-spec-alignment`.

**Non-Goals:**
- Changing code, shared files, profiles, images or CI.
- Making `parity.py check specs` pass against `hull-ref-22`.
- The `hull-ref-23` tag, its adoptions and the manifest.
- `share-runtime-cases` and the toolchain kits.
- Checking the wrappers' own capabilities with a tool. The new rule is kept by review.

## Decisions

### D1. Target: the reference's `main`, the candidate for `hull-ref-23`

The user decided this on 2026-12-23. The wrappers align with the main specs of `hull-core` `main` as this change leaves them. The commit to tag later is `main` after `share-runtime-cases`.

**Why.** The neutral texts of D3 land in `main` and reach the wrappers only with `hull-ref-23`.

**Alternatives:**
- *Align with `hull-ref-22`, with temporary variants for every neutral text.* A variant keeps the reference's title, so the five shell-specific titles would need an `omitted` entry plus a temporary copy in the wrapper's own capability. The `hull-ref-23` adoption would then remove all of them.
- *Align with `hull-ref-22`, without neutral texts.* Every shell-versus-agent difference would stay a permanent variant in five wrappers, which design D4 of `check-wrapper-spec-alignment` rejects.

### D2. Acceptance through the dry-run plan

For each wrapper `<w>`, run from `hull-core` on `main`:

```bash
python3 -I tools/propagate.py ../hull-<w> hull-ref-22 HEAD
```

The plan's `requirement work:` must list no `before` item. Its `range` items must all come from other changes of the range. Today these are the same two in every wrapper:
- `session-container-engine` "Nested containers have no default task limit";
- `session-container-engine` "Nested engine defaults and PID-namespace-safe reconciliation".

Both come from `align-nested-task-limit`. That change edited the shared `launcher/engine/containers.conf`, so a wrapper's code gains the behavior only with the adoption. The adoption transcribes them, and the wrapper's specs never run ahead of its code. A `range` item that this change causes, such as a neutral text a wrapper did not take, fails the acceptance.

`parity.py check specs` keeps comparing with the pinned `hull-ref-22`, so it stays red until each wrapper adopts `hull-ref-23`. No selector entry or automatic step runs it. `docs/propagation.md` states this in place of "until `align-wrapper-specs` ends".

### D3. Reference texts first, synced early

Task groups 1 and 2 run in `hull-core` before any wrapper is edited.

**Group 1, the survey.** This group edits nothing.
- It reads the plans of all six wrappers and pairs each `extra` with the missing reference requirement it may replace.
- It classifies each candidate reference text below.
- Its result is a list with one decision per requirement. The record keeps that list.

**Group 2, the reference texts.**
- It writes the product deltas of this change: MODIFIED, RENAMED or ADDED blocks. Every requirement text stays at most 500 characters.
- It syncs all of this change's deltas into `openspec/specs/`, the two family deltas included, through `openspec-sync-specs`, and merges the result into `main`. The plans compare with `main` specs, so an unsynced delta would be invisible to them.
- The later archive then finds every delta already synced.

The neutral words are the same in every text:
- **agent container** for the session's container, as the reference's own guidelines already say;
- **the application** for what the session runs: Bash in the reference, the agent CLI in a wrapper;
- **the session's arguments** for what the entry forwards.

The candidates come from the 2026-12-23 plans. Each is a reference requirement whose text at least two agent wrappers change where it names the shell, Bash or the reference, plus the five titles that name the shell:

| Capability | Requirement | Default treatment |
| --- | --- | --- |
| `container-isolation` | Agent containers drop all capabilities and privilege gains (from the shell-specific title) | Rename to this neutral title, which `hull-amber` already uses, and use neutral text |
| `container-isolation` | Shell options do not weaken the network boundary | Neutral shared boundary rule. The reference's "no approval-bypass control" becomes a neutral rule on approval preferences, or a requirement of its own |
| `container-isolation` | Engine-provided device mounts allow pseudo-terminals | Neutral text |
| `container-isolation` | Process budget falls back to the process rlimit | Neutral text |
| `container-launcher` | Optional session lifetime limit | Neutral text |
| `container-setup` | Saved budgets govern managed launches and verification | Neutral text |
| `container-setup` | Verified readiness with separate authentication status | Neutral text |
| `macos-launcher` | Bounded environment forwarding | Neutral text |
| `macos-launcher` | Protected managed installation in the guest | Neutral text |
| `network-egress` | Provider access for remote inference | Neutral text |
| `persistent-state` | Shared state by default (from the shell-specific title) | Rename to this neutral title, and use neutral scenarios in place of Bash history |
| `runtime-image` | The runtime image starts Bash | Reference-only: stays, and each wrapper declares it `omitted` |
| `shared-launcher` | PowerShell files pass PSScriptAnalyzer and logic tests | Neutral text |
| `toolchain-library` | Agent variables are declared in the profile | Neutral text |
| `windows-launcher` | Arguments reach the session unchanged (from the Bash-specific title) | Rename to this neutral title, with neutral text |
| `windows-launcher` | Network modes from setup, without delegation | Neutral text |

The survey can drop a candidate or add one, with its reason in the record.

A neutral text must stay true for the reference. When none can, the reference keeps its text, and each wrapper declares the requirement `omitted`.

A shared behavior that a wrapper states and the reference lacks is added to the reference in group 2, if the reference's code has it too.

**Purposes.** The `persistent-state` Purpose stops naming Claude. Group 2 also neutralizes any other product Purpose that names the shell. These are direct edits of `openspec/specs/`, because a delta cannot carry a Purpose. The record names each one.

**Late finding.** A wrapper group may find another reference text that is false only because of its wording. It then stops, and the rewrite goes through group 2's steps in a new `hull-core` branch. Every wrapper that is already aligned takes the new text again before the acceptance.

### D4. Order of preference for each departure

For each `before` item, the first option that holds is the one used:
1. **Take the reference text**, with the wrapper's names, when it is true for the wrapper.
2. **Take the neutral reference text** of D3.
3. **Split.** The agent's own part goes to the wrapper's own capability, and the reference text is taken when what remains is true.
4. **Declare a `variant`**, with the wrapper's text and its reason, when the requirement must say something different for this agent. An example is `hull-opal`'s provider default.
5. **Declare `omitted`**, with its reason, when the requirement does not apply to the wrapper.

A requirement is true for a wrapper by construction when shared files implement it, because those files are copied unchanged. A requirement that depends on per-wrapper files is checked against them: the profile, the agent launcher part, the `Containerfile`, the help, the README and the per-wrapper tests.

**False copies.** The check cannot see a wrapper text that equals the reference but is false for the wrapper. For example, `hull-opal` copied the reference baseline on 2026-12-14. Its copy includes `container-launcher` "Offline is the default runtime mode", which refuses `provider`, the Rovo Dev setup default. So the survey lists every reference requirement that states a fact true only for the reference: a shell, no agent CLI, no authentication method, or `provider` refused. Each wrapper group reviews those requirements even where its text is equal.

If the reference text is right for the family but those files do not do what it says, the change edits no code. The departure is declared, with that reason, and the record and `open-items.md` list it as a defect for a later change.

A session script under `.scratch/align-wrapper-specs/` may render a reference block with a wrapper's names and print the digests of the candidate main specs through `tests/spec_alignment.py`. Every block it renders is still reviewed against the rules above before it is written. The script is not a tool of the repository, and it is removed with the scratch.

### D5. Extra requirements and the wrapper's own capabilities

Each `extra` in a product capability is:
- **deleted** when a reference requirement supersedes it, usually under a newer title that the plan lists as missing in the same capability. The reference's text then comes in under item 1 of D4;
- **moved** to the wrapper's own capability when it states the agent's own rule;
- **left to the reference** when it states a shared behavior that the reference lacks. Group 2 adds it, and the wrapper takes the reference's text.

In the wrapper's own capabilities:
- a requirement that restates a product requirement is removed, and the product text applies. A restatement is judged by the behavior it states, not by its title or digest (D11);
- a capability left with no requirement is deleted;
- the remaining text keeps the wrapper's wording, because the check does not compare it.

`hull-amber` gets `claude-wrapper`. It is named after its display name, as `hull-opal`'s `rovo-dev-wrapper` is, and holds its moved agent rules. The other wrappers keep the names of their own capabilities, because renaming them would be churn with no gain.

### D6. Exception files

Each wrapper that needs one gets `openspec/reference-exceptions.json`, in the format of design D4 of `check-wrapper-spec-alignment`.
- Entries are sorted by capability, then by requirement.
- Each `reason` states the agent's fact. For a defect it names the record entry.
- Each `reference` digest comes from the candidate main specs.

A wrapper that needs no exception has no file. Later edits to `main` before the tag can make an entry stale, for example a product requirement modified by `share-runtime-cases`. The gate of D8 finds that before `hull-ref-23`.

### D7. Product Purposes in the wrappers

Each product capability's Purpose in a wrapper becomes the reference's Purpose, with the wrapper's names. The check does not compare Purposes, so this is a reviewed edit. New capabilities copy the reference Purpose.

### D8. The tag gate

The ADDED requirement "A new tag leaves the wrappers no older requirement work" makes D2 a standing step. `docs/propagation.md` gets it before "Check CI and tag":
- one dry run for each wrapper, from its pinned tag to the commit to tag;
- no `before` item is allowed;
- `range` items are left for the adoption.

The step runs again before `hull-ref-23`, after `share-runtime-cases`.

Once every wrapper holds a manifest, wrapper CI keeps the specs aligned at the pinned tag. The gate then guards only against a wrapper that merged with red CI, or a range that made an exception stale.

### D9. Branches, commits and records

- **`hull-core`.**
  - Group 2 works on branch `align-wrapper-specs-reference` and merges into `main` before any wrapper group starts.
  - The final group works on branch `align-wrapper-specs` and carries the acceptance, the record and the shared memory.
- **Wrappers.** Each wrapper works on its own branch `align-wrapper-specs`. Its commits split the work, for example created capabilities, departures, own capabilities, and the record. It merges locally into the wrapper's `main` when its checks pass.
- **Task checkboxes.**
  - Checkboxes are marked in branch commits.
  - A wrapper group's checkboxes are marked in one `hull-core` commit on `main` after that wrapper merges, as each task marked after a merge gets its own commit.
  - A merge commit holds no edit of its own.
- **Records.** Each wrapper's `docs/validation.md` gains a section at the top, "Spec alignment with the reference (<date>)", which lists:
  - its plan counts before and after;
  - the capabilities it created;
  - every exception, with its reason;
  - the extras it deleted or moved;
  - the copies it removed from its own capabilities;
  - the defects found;
  - its checks.

  `hull-core`'s record "Change `align-wrapper-specs` (<date>)" keeps the survey list, the neutral texts, the Purpose edits, a summary for each wrapper, the final plans and the checks.
- **Push.** Nothing is pushed until the user asks.

The wrapper groups are independent once group 2 has merged. Separate sessions or agents can apply them. `hull-opal` goes first, because its 18 items test the procedure on a small set.

### D10. Verification in the session

- **For each wrapper:**
  - the dry-run plan of D2;
  - `openspec validate --specs`, run in the wrapper;
  - `git diff --check`;
  - `python3 -I tools/legacy-names.py ../hull-<w>`, run from `hull-core`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs`, run in the wrapper;
  - a search of the wrapper for each renamed or removed title, outside `openspec/changes/archive/`.

  Subagents on a cheaper, faster model may run these checks in parallel. Each one gets a prepared script with its own scratch directory and log, and its report is checked against the log.
- **In `hull-core`:**
  - what `python3 -I tools/select-tests.py` prints for the change's files, with its `map sha256`;
  - `openspec validate align-wrapper-specs --strict` and `openspec validate --specs`;
  - `python3 -I tools/parity.py check block section`;
  - `git diff --check`;
  - the privacy check of every branch.
- **Search in `hull-core`.** `docs/` and `tests/` are searched for each renamed reference title, for example in `docs/launcher-test-map.md`.
- **Final acceptance.** All six plans run on `main` after the last wrapper merges. The record keeps their `requirement work:` lines.

### D11. Fixes after the verification of 2026-12-23

The verification of 2026-12-23 found that the merged work misses part of this change's own rules. The user asked to add the fixes of its critical and warning findings to this change (2026-12-23).

**Findings.**
- **Copies under other titles.** Own capabilities still restate product requirements. Step C removed only the requirements that have a product requirement's title or digest, so copies stay in `container-session` of `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, and in `rovo-dev-wrapper` of `hull-opal`. Examples:
  - `hull-jade`'s "Session name and init process" repeats the `--init` and `CONTAINER_NAME` scenario of `container-launcher` "Owned container lifecycle";
  - "First-user setup guidance", which `hull-amber` deleted as superseded, stays in four wrappers.
- **A scenario false for the wrappers.** `container-launcher` "Transparent invocation and terminal handling" has the scenario "Shell invocation", which holds only where the application is Bash: with and without `--hull-shell`, an agent wrapper runs different programs. The body also lost the TTY rule, and the bootstrap's scenario lost signals and exit status.
- **A title false for the wrappers.** The old `network-egress` runtime-mode title is false for every wrapper. Each profile declares authentication methods, so its default is `provider` (`default_mode` in `launcher/core.sh`).
- **Entrypoints not stated.** `hull-amber`'s exception for `runtime-image` "The runtime image starts Bash" says that `claude-wrapper` states the image entrypoint, and it does not. `hull-amber` and `hull-jade` state their entrypoint nowhere, against the scenario "Behavior only the reference has".
- **An unrecorded tool fix.** Commit `90397ea` changed `tools/legacy-names.py` on `main`, outside a branch, and its selector output is not recorded. Its citation matches any line of `container-launcher` that contains `` --container-setup` ``, and no test covers a wrapper's form.

**Restatement test.** An own requirement restates a product requirement when a product requirement states the same behavior, whatever the title or the wording. A behavior that `launcher/`, `network/` or `setup/` implements is shared, so a requirement that states only such behavior is never an agent rule. Each own requirement of the six wrappers gets one decision, with its reason:
- **agent rule**: it stays;
- **restatement**: it is removed, and the decision names the product requirement that applies;
- **split**: the shared part is removed, the agent's part stays as a requirement of its own, and the decision names the product requirement;
- **shared behavior the reference lacks**: the reference adds it (D3, D5), each wrapper takes the reference's text, and the copies are removed.

A title or a rule found in two or more wrappers' own capabilities is a shared-behavior candidate. It stays an agent rule only with the agent fact that makes it so. A session script under the scratch directory orders the review: for each own requirement it prints the product requirements with the most tokens in common, and it lists the titles that repeat across wrappers. Each requirement is still reviewed and decided by hand.

**Reference texts.**
- "Shell invocation" states what `--hull-shell` does in every wrapper: Bash receives the remaining arguments and input unchanged, and the wrapper returns Bash's exit status. The equivalence with an invocation without `--hull-shell` stays in `shared-launcher` "Common launcher interface", for a profile whose command is a shell.
- The body of "Transparent invocation and terminal handling" states the TTY rule again, and "Guarded pipeline and terminal" names signals and exit status again.
- The old `network-egress` runtime-mode title is renamed to "Runtime modes with a profile default".
- `wrapper-spec-alignment` "A wrapper's own capability holds only its agent's rules" states that a restatement counts under any title or wording, with two scenarios.

These texts reach `main` before any wrapper takes them, through the steps of group 2, and are synced early. Each wrapper takes them, so the plans again list only the two `range` items of D2.

**Entrypoints.** Each wrapper's own capability states its image's entrypoint and home, as its `Containerfile` and profile set them. The new statements are `claude` in `hull-amber`'s `claude-wrapper` and `codex` in `hull-jade`'s `container-session`. The reason of each `runtime-image` "The runtime image starts Bash" entry names the requirement that states the entrypoint.

**`tools/legacy-names.py`.**
- The old-option citation is narrowed to `` an operator runs `hull- ``. That text matches the scenario line of "Old option names have no special meaning" in the reference and in every wrapper, so the citation "receives `--container-setup` as its argument" is needed again.
- `tests/test_legacy_names.py` gains a case: a wrapper-named scenario line is cited, and another line of the same spec that names `--container-setup` is reported.
- The fix goes on a branch. The record keeps the selector output of `90397ea` and of the fix, with the manual Python 3.9 compile that the selector lists.
- `90397ea` stays in the history, and the record names its departure from D9.

**Branches and records.**
- **`hull-core`.**
  - Branch `align-wrapper-specs-fixes-reference` carries the planning update, the reference texts and the tool fix. It merges before any wrapper starts.
  - Branch `align-wrapper-specs-fixes` carries the acceptance, the record and the shared memory.
- **Wrappers.** Each wrapper works on branch `align-wrapper-specs-fixes`.
  - Its record "Spec alignment with the reference (2026-12-23)" gains a subsection "Fixes after verification (<date>)".
  - The subsection lists the decisions applied, the requirements removed, split or added, the exception reasons edited, the entrypoint requirement and the checks.
- **Checkboxes.** The checkbox rules of D9 hold.
- **`hull-core` record.** The record "Change `align-wrapper-specs` (2026-12-23)" gains the same subsection. It holds the findings, the decision list, the texts, the tool fix, a summary of each wrapper, the final plans and the checks. The earlier summaries stay as written, and the subsection names what supersedes them.

### D12. Fixes after the verification of 2026-12-24

The verification of 2026-12-24 found five warnings in the fixes of D11, and checking the image texts for them found two more problems. The user asked to fix all the warnings, and chose to declare `hull-jade`'s missing editor rather than change its image (2026-12-24).

**Findings.**
- **Image texts false for three wrappers.** The own requirements "Runtime image entrypoint and home" of `hull-cobalt`, `hull-quartz` and `hull-slate` state that the image sets the profile's configuration variable. Their `Containerfile` sets none; the shared launcher sets it in every session (`launcher/core.sh`).
- **A test that misses its defect.** The case that task 10.5 added to `tests/test_legacy_names.py` passes with the citation of `90397ea`, because the line it expects reported has no backtick.
- **One rule in six wrappers.**
  - All six "Runtime image entrypoint and home" requirements state the same home and working directory, which is the second sentence of `runtime-image` "The runtime image starts Bash".
  - `hull-quartz` and `hull-slate` list the same common toolset, which every image of the family installs.
- **Partial restatements.** Requirements classed as agent rules still restate product requirements:
  - `hull-opal` "Private Rovo Dev state" restates `toolchain-state` "Launch-time conflicts stop the session" and the state-path rules of `persistent-state`;
  - the toolset requirements of `hull-cobalt`, `hull-quartz` and `hull-slate` restate `runtime-image` "Runtime image inputs are pinned": no OpenSpec, a base by digest. Those of `hull-quartz` and `hull-slate` also repeat their entrypoint;
  - `hull-slate` "Common label namespace" states the ownership label, which `launcher/core.sh` sets and checks for every wrapper.
- **A missing follow-up.** The selector output of task 2.6 lists a manual Windows PowerShell 5.1 step for `tests/windows/shim_tests.ps1`, but "Follow-up after closure" said "None".
- **Image texts false for wrappers, found while checking the above.**
  - `runtime-image` "The runtime image sets the default editor" is false for `hull-jade`, `hull-quartz` and `hull-slate`, whose image `ENV` sets no editor. Every session still receives `EDITOR=nano` and `VISUAL=nano` from the shared launcher.
  - `hull-jade`'s image does not install `nano`. `runtime-image` "A terminal editor is available in the runtime image" is false for it, and its sessions name an editor they lack.

**Reference texts.**
- "The runtime image starts Bash" keeps only the entrypoint and the absence of an agent CLI.
- "The runtime image home and working directory" states the shared part: `HOME=/hull-home` created in a layer, `/workspace`, and a home without credentials.
- "The runtime image provides the common toolset" lists the packages every image installs. Python 3, Bubblewrap and `nano` keep their own requirements, so the list holds for `hull-jade` too.
- "The runtime image sets the default editor" is removed. `container-launcher` "Transparent invocation and terminal handling" already states that every session receives `EDITOR=nano` and `VISUAL=nano`, and its scenario "Locale and proxy forwarding" states that a host editor does not reach the session.
- `container-launcher` "Session containers carry one ownership label" states the label rule that `hull-slate` held.

**Wrappers.**
- Each own requirement "Runtime image entrypoint and home" becomes "Runtime image entrypoint". It states the image's entrypoint. Where the image's `ENV` sets the agent's configuration variable, it also states that variable: `CLAUDE_CONFIG_DIR` in `hull-amber`, `CODEX_HOME` in `hull-jade` and `HULL_OPAL_CONFIG_DIR` in `hull-opal`.
- Each `runtime-image` "The runtime image starts Bash" entry carries the new digest and names "Runtime image entrypoint".
- The decisions of 10.2 for the requirements of the partial-restatement finding are revised with the restatement test of D11. Each revised decision supersedes the earlier one, and the record names both.
- `hull-jade` declares `runtime-image` "A terminal editor is available in the runtime image" `omitted`, with the reason that its image does not install `nano`. An open item in the shared memory records the defect for a maintenance change that adds `nano` to its `Containerfile`. This follows the proposal's rule for a behavior that a wrapper's own files lack.

**Image check.** A scratch script reads the seven `Containerfile`s. It checks each `runtime-image` product requirement that names an image fact against each one: a package, an `ENV` value, `WORKDIR`, `ENTRYPOINT` or the home. It checks each own entrypoint requirement against its wrapper's `Containerfile` too. A mismatch that this section does not name gets a text or an exception decided as in D4, and the record names it.

**Test.** The line that the case expects reported names the old option in backticks, so the case fails with the citation of `90397ea`. A disposable clone shows it failing there and passing with the fix.

**Follow-up.** `tasks.md` lists the Windows PowerShell 5.1 run under "Follow-up after closure", and the record lists it as pending.

**Branches and records.**
- The rules of D11 hold, with new branch names: `align-wrapper-specs-warnings-reference` and `align-wrapper-specs-warnings` in `hull-core`, and `align-wrapper-specs-warnings` in each wrapper.
- Each record gains a subsection "Warning fixes after verification (<date>)". It names the decisions and texts it supersedes, and the earlier subsections stay as written.

## Risks / Trade-offs

- [A wrong neutral text spreads to six wrappers] → The survey of group 1 reads all six wrappers before any text is written. The texts merge in `hull-core` before any wrapper copies them, and the change's verification reviews them once.
- [A wrapper's specs claim behavior that its own files lack] → D4 checks every requirement that depends on per-wrapper files against those files. A mismatch is declared and listed as a defect, never hidden by copying the reference.
- [`main` moves before the tag and reopens work] → The gate of D8 runs again on the commit to tag. A product requirement changed later shows as `range` and goes to the adoption. A stale exception shows as `before` and is fixed before the tag.
- [`check specs` stays red against `hull-ref-22` until the adoptions] → No automatic step runs it. `docs/propagation.md` and the shared memory state it. The plans are the measure until then.
- [Hundreds of hand edits hide mistakes] → The plan is mechanical and lists every remaining item. Each record lists every exception, deletion and move, and the verification can sample them.
- [The work spans many sessions] → Each wrapper group closes on its own, with its checks, record and merge. The shared memory names the groups that are still open.
- [A check that compares titles and digests misses a copy, as step C's did] → The fixes judge each own requirement by its behavior (D11). The screening script only orders the review, each decision carries its reason, and the record keeps the list.
- [Image texts are checked against the specs, not against the images, as with `nano` in `hull-jade`] → The image check of D12 reads every `Containerfile` against the image requirements.
