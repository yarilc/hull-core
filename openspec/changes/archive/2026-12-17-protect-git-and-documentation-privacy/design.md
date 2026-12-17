# Design

## Context

All 17 checkouts currently resolve both Git identities to GitHub noreply addresses. None has an active local hook or a custom hook path. A correct default did not prevent the earlier exposure. A hosted check runs only after a push has transferred the objects.

The product packager already treats validation reports as source material. The kit packager starts from tracked files and allows selected exclusions to be overridden. Two tests in `tests/test_kit_packaging.py` explicitly expect a validation report and a local link to it. The recorded archive digest prefixes for both affected kit releases match reconstructions from the local tags.

## Goals / Non-Goals

**Goals**

- Catch accidental disclosures before transfer and independently before release. Make the same rules usable in a single checkout, with a staged index, and against generated files.
- Keep examples reproducible and preserve the meaning of recorded results, including the distinction between real and synthetic runs.

**Non-goals**

- Erasing published data, modifying old refs or assets, rotating credentials, changing the family license holder or anonymizing public project ownership.
- General secret detection, rewriting arbitrary Git messages or policing personal names in free prose automatically. Editorial review covers context that pattern matching cannot determine.
- Changing sandbox behavior, the existing release version or the rules for verifying old downloads.

## Decisions

### D1. Distribute one offline policy through both reference series

Put the canonical Python standard-library checker in `.github/scripts/privacy.py` in `hull-core`. Keep an identical copy in `toolchain-kit/.github/scripts/` and enforce equality in a reference-only test. Release scripts load the sibling module explicitly by file path so isolated Python works. Propagate with the existing product and kit tools. A workspace-only script would be unavailable in standalone CI. Separate policies would drift.

Expose `identity` for the effective local author and committer, `staged` for the index, `check --ref <ref>` for Git objects and the candidate tree, and `hooks install|status|remove` for one clone. Keep archive and note inspection callable without Git for existing exported product builds. Check results use the same exit semantics locally and in CI.

### D2. Fix the boundary once and inspect the actual objects

The table records local `origin/main` snapshots on 2026-12-17. The checks cover all 37 commits then ahead of these snapshots. No live fetch was used. Keep the full commit IDs as an immutable set in the shared checker, without product identifiers. Require exactly one matching ancestor for each candidate. A changing branch tip could silently exempt a new leak.

| Repository | Last exempt commit |
| --- | --- |
| `al2023-systemd-toolchain` | `8c407b8c3fcc05e44d56f46553f12426c443f702` |
| `docgen-toolchain` | `3c2c022257da6e6693ab544f7cce4f65ca4927b7` |
| `go-toolchain` | `d06454ee3c68fd5a897765058fcd6145ea59e91e` |
| `hull-amber` | `c3f38dc8dde4a2dc91329da64c7441bb28c52bf3` |
| `hull-cobalt` | `0c824c600dd9bd05f810ed19795590073fcdb928` |
| `hull-core` | `92a3ccf81f83c3022c6feaecf9498c93b2966894` |
| `hull-jade` | `074067b39730c698d9814613f3f46ae7333ee499` |
| `hull-opal` | `379bd2c70666b3ba023b6b6625d439bce4da9d77` |
| `hull-quartz` | `f22a1823e5cb9264389b24b1d0b6ed18afb8e49b` |
| `hull-slate` | `c150d4968495830274d03f3691a7ba5c7d57eaf1` |
| `jvm-toolchain` | `93244b76bebff2d85b45b06f991b36faf7ee6700` |
| `node-toolchain` | `966a49f76e385d162afc42f6f7506186e9ba0d12` |
| `openspec-toolchain` | `69c053ecc98bc25c3e90708a4b17700bf5db3871` |
| `powershell-toolchain` | `57c5dfef508c95aa4e4f13eba195fe38aec16a96` |
| `python-toolchain` | `fe039f7625bf13087655613e13d25ebbbcddf601` |
| `rocky9-systemd-toolchain` | `11d1be55cd5ef1a8391ad2365aab207f0ba16d3a` |
| `rust-toolchain` | `e2d580f849fe7f9aa7c91284553681aa016323b4` |

Inspect the commits reachable from each proposed tip minus its boundary and all boundary ancestors. Include merged branches. Disable replacement objects, reject shallow or incomplete history and resolve input as an object ID or an unambiguous ref. Inspect each annotated tag object down to the commit, even if the commit has already been checked. Reject unsupported targets. Use raw author, committer and tagger headers. A mailmap changes presentation only.

Accept a GitHub login or decimal ID plus login at the exact domain `users.noreply.github.com`, including GitHub's noreply bot form. Check the entire address, with no suffix match or whitespace. Allow the exact GitHub web-flow service mailbox only as committer. Never infer a new address from a private one. Preserve names and the project's existing attribution conventions. Report a role and short object ID on refusal. Authors can configure the noreply address locally through `git config --local user.email` and remove conflicting overrides themselves.

### D3. Protect transfers on the machine that pushes

Offer explicit installation from a reviewed checkout. Copy the approved checker and small launchers into the repository's private Git hook directory, shared by its linked worktrees. Never execute a checkout-controlled script from an installed hook. Preflight every destination, refuse symlinks, custom hook paths or owner conflicts without partial changes, and use a managed manifest to support idempotent installation, update and removal. Preserve unrelated hooks, edited files and global configuration. Expose status for missing, stale or conflicting installations.

- `pre-commit` and `pre-merge-commit` read the effective Git author and committer, including environment overrides, and check staged documentation from index blobs. Reading worktree files would miss a partially staged disclosure.
- `pre-push` consumes all ref updates from Git. Skip deletions, inspect every other local object ID, deduplicate commits and fail the whole transfer on error. Use the fixed boundary even for a new ref. Do not query a remote or trust the checked-out branch as the proposed tip.
- The manual equivalent checks each proposed branch and tag with `check --ref`. Document it in `docs/propagation.md` and the common workspace guidance. Activation is per clone. CI remains mandatory because hooks can be absent or bypassed.

### D4. Clean current material and check for recurrence

Inspect tracked Markdown, documentation and help templates, rendered help, text guides, OpenSpec material including archived changes and workspace history, `release-smoke.json` and profile examples in `tests/test_launcher.py`. Include fenced text and links. Read Git blobs without following symlinks. Check the full candidate tree, plus newly introduced sensitive lines in intermediate commits since D2 so a later deletion cannot hide a new disclosure. Compare each changed blob to its parent versions, accounting for merges and renames. Never flag removed baseline text merely because it appears in a diff.

- Detect mailboxes, literal home components under Linux and macOS, drive-letter Windows paths, WSL profiles and machine-specific volume checkout roots. Normalize separators, case for Windows paths, escaped backslashes and encoded link destinations for matching. Use component boundaries and a small documented set of synthetic or system profiles. Prefer `$HOME`, `%USERPROFILE%`, `<workspace>`, `me` or `operator` in examples. Retain suffixes and drive case where relevant.
- Distinguish reserved example domains, Git transport syntax, system service units, package coordinates and intentional public attribution. Restrict exceptions to the matched token and its context. Review real names, third-party contacts, machine identifiers and local metadata manually across the current trees. Keep platform descriptions, required operator aliases, legal attribution, public links and actual outcomes. Keep the stricter shared-memory rules.
- In the current copies of historical documents replace identifying fragments only. Mark sanitized transcripts where exact output matters. Update templates first and regenerate derived files through the renderer. Preserve the lower-case Windows profile example in the shared test and the corresponding spec with a synthetic login. Remove both mailbox occurrences in the archived dependency review while retaining the same-maintainer finding.
- Emit only a rule, a safe relative path and line or an opaque location, plus a short object ID when applicable. Capture subprocess errors. Never echo suspicious input, paths, raw diffs or excerpts. Use synthetic values in tests and counts in permanent evidence.

A blacklist of observed values would republish the data and miss the next user. Broad exclusions for tests or historical documents would retain the original disclosures.

### D5. Verify the bytes intended for distribution

Run the repository check in both CI templates after the existing full checkout and Python setup, before checks that could log the offending text. Cover the tested tree and PR head history, main pushes and the fully qualified tag ref on release calls. Require the tag to peel to the tested commit. Keep CI read-only. Running only on the latest commit would miss merges and taggers.

In both packagers, inspect member paths and actual documentation bytes in each staged tar and ZIP before moving output into place. Read members directly without extracting or running them. Reject forbidden members and unreadable documentation. Check final notes before printing them, including the product's generated pin section. Exercise note generation during dry-runs with output discarded. The product dry-run must tolerate a development version without a matching changelog section where existing CI permits it. Require complete notes on tagged releases. Keep smoke checks from echoing private field values. Preserve checksum, mode, reproducibility, link, provenance and extracted-archive checks.

Give the kit packager a separate set of mandatory exclusions for `docs/validation.md`, `AGENTS.md` and `CLAUDE.md`. Keep `release-smoke.json` excluded. Apply the new rules before expanding includes. Simply adding names to `EXCLUDED_FILES` would also silence the build-reference check. A required repository-only record must instead fail packaging. Keep eligible helpers such as `tools/bundle.py`, pin links to excluded reports at the source commit and preserve fragments. Product packaging enforces the same exclusions even if an unexpected manifest lists a record.

### D6. Roll out through the existing adoption process

Use the reference selector and the existing shared file inventories. Keep tests for the two policy copies in the reference and cover standalone execution in synthetic repositories. Update `tools/test-areas.json` for the checker tests. Sync agent guidance through `tools/parity.py`. Use the next available annotated `hull-ref-N` and `kit-ref-N` with dry-runs, normal adoption records and manifest checks. Keep sibling-specific edits separate from generated copies.

## Risks / Trade-offs

- **Previously distributed content remains readable.** Document residual exposure without publishing a map of sensitive values. No tag movement, replacement archives or force pushes.
- **False positives can obstruct adoption.** Use representative synthetic fixtures and narrowly scoped exceptions. Reject silent skips and test adjacent private values.
- **A check run only on GitHub is too late to prevent the first transfer.** Install local checks on pushing clones and provide the manual command. The checker cannot control uploads from other clients.
- **History checks grow over time.** Batch object reads, cache by blob ID and deduplicate tips within a run. Keep the reviewed boundary fixed.
- **A new clone may lack the required history.** Explain how to obtain a complete clone. Never treat missing data as a successful review.

## Migration Plan

1. Introduce the checks with synthetic regression coverage. Apply the editorial substitution in the current Windows example as part of the source cleanup. Keep the delta identical to that sanitized requirement so later synchronization retains it. Check the actual reference commit before creating either reference tag. Keep earlier historical evidence in Git.
2. Adopt each reference series locally, sanitize sibling-specific files and verify every resulting candidate, including the local-only commits. Publish nothing as part of the rollout.
3. On pushing hosts, enable the reviewed hooks explicitly and verify status. When a future release is authorized, check its normal publication evidence.
4. To roll back a faulty guard, remove only managed hook files and deliver a corrective commit through the same reference series. Retain redactions and hold publication until the replacement checks pass.
