# Spec Delta

## ADDED Requirements

### Requirement: Private email addresses stay out of new Git identities
Each family repository SHALL require GitHub user noreply addresses for new human authors, committers and annotated taggers. Only the exact GitHub web-flow service address is additionally allowed for a committer. The check SHALL inspect raw identities independently of display aliases, cover every commit reachable beyond the repository's fixed public baseline, and refuse an incomplete inspection.

#### Scenario: An override changes one identity
- **WHEN** the effective author or committer of a local commit uses a personal address despite a safe repository default
- **THEN** the installed local check stops the commit and identifies the failing role
- **AND** both the legacy username and numeric-ID-plus-username GitHub noreply formats pass

#### Scenario: Older history is preserved
- **WHEN** a candidate descends from the recorded public baseline and a private address occurs only in that baseline or its ancestors
- **THEN** that address does not block the candidate and the check changes no object, ref or asset

#### Scenario: A merge conceals an offending commit
- **WHEN** a merge has safe identities but one commit introduced on a side branch has a private committer address, even one masked by a mailmap
- **THEN** the check rejects the candidate and identifies the offending commit and role

#### Scenario: History cannot be established
- **WHEN** the baseline is missing, the candidate has unrelated history or inspection is incomplete
- **THEN** the check fails with recovery guidance and does not silently advance the baseline

### Requirement: Local protection before publication
Each family checkout SHALL provide an explicit, reversible way to enable local commit, merge and pre-push checks. Activation SHALL preserve existing hooks and global Git configuration. Before transfer the enabled checks SHALL inspect every proposed non-deletion ref, including annotated tag identities, and reject the entire push on any failure. The family workspace guidance SHALL describe activation and the manual check for an unconfigured checkout.

#### Scenario: Existing hook belongs to the operator
- **WHEN** activation would replace an unrelated hook or redirect a configured hook directory
- **THEN** activation leaves the configuration and files unchanged and explains how to integrate the check manually

#### Scenario: Multiple references are pushed
- **WHEN** a new branch, a deletion and an annotated tag pointing at an already checked commit are offered together, and the tagger uses a private address
- **THEN** the tagger fails the check before transfer, even if the current branch is safe
- **AND** a deletion alone introduces no identity to check

#### Scenario: Local protection is removed
- **WHEN** the operator deactivates protection in one clone
- **THEN** only unchanged files or settings installed by that activation are removed and other repositories remain unaffected

### Requirement: Anonymized documentation and examples
Every family repository SHALL keep personal email addresses, identifiable user profile paths and operator-specific workspace roots out of its current documentation, including templates, help, validation and smoke records, OpenSpec specs, plans, archived files and shared memory. Shared examples in launcher tests SHALL use synthetic profiles. The documentation check SHALL include fenced examples and diagnostic transcripts.

#### Scenario: A profile is copied from a real session
- **WHEN** a tracked record names a personal macOS, Linux, Windows or WSL home, or embeds a workstation-specific volume and checkout root
- **THEN** the check fails until the identifying part is replaced by a variable, placeholder or documented synthetic profile
- **AND** a safe example can retain its drive syntax, path suffix, technical measurements and outcome

#### Scenario: Third-party contact in an archived proposal
- **WHEN** an archived document contains a personal maintainer mailbox
- **THEN** the check rejects it even when the contact came from a public registry
- **AND** describing the maintainer relationship without the mailbox is accepted

#### Scenario: An intermediate commit exposes a private value
- **WHEN** a commit after the baseline introduces an identifying path in documentation and another commit removes it before the push
- **THEN** the history check rejects the outgoing range
- **AND** removing an existing baseline finding alone passes the history check

#### Scenario: The worktree differs from the index
- **WHEN** a personal address is staged but the unstaged copy has already been anonymized
- **THEN** the installed commit check rejects the staged version without printing the address

#### Scenario: Intentional public attribution
- **WHEN** a document contains the required license attribution, public project URLs, a public operator alias, a synthetic example address or a versioned package reference
- **THEN** those values alone do not fail the check or require removal
- **AND** neighboring private data still fails

### Requirement: Privacy diagnostics do not repeat findings
Local and hosted checks SHALL report the category and a safe location for each failure without printing matched values, source excerpts, full identities, private absolute paths or unfiltered tool errors. Unreadable required inputs SHALL fail the check.

#### Scenario: A finding occurs in validation evidence
- **WHEN** an offending line or its file name includes personal information
- **THEN** diagnostics give the rule and line number with a safe repository-relative location or opaque file identifier
- **AND** neither output stream nor the recorded validation summary contains the identifying text
