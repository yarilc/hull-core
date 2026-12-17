# Proposal

## Why

Four distinct commits reachable through published releases expose a personal email address. Personal profile paths and a third-party contact also survive in tracked documentation, and two OpenSpec kit releases shipped a validation report containing a Windows profile identifier.

## What Changes

- Protect new Git author, committer and annotated tagger addresses in all 17 repositories. Check effective identities locally, check outgoing objects before transfer and repeat the checks in CI. Keep diagnostics free of the rejected values.
- Anonymize the current copies of guides, validation records, examples, OpenSpec material (including archived plans), release evidence and the shared launcher fixture. Preserve intentional public attribution, technical results and the behavior under test.
- Check tracked documentation for personal email addresses and identifying host paths. Verify rendered documentation in both release archive formats and in release notes before publication. Keep validation records and maintainer instructions out of future packages.
- Make all corrections in new commits. Leave existing commits, tags, release assets, checksums and attestations intact. Previously distributed copies will still contain the original data.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `family-workspace` — Define local Git identity checks, the documentation privacy rules and safe reporting across the family.
- `github-releases` — Require the product CI and publication workflows to check Git metadata, tracked documents and the actual release output.
- `toolchain-releases` — Apply the same checks to kits, exclude repository-only records even with explicit includes and preserve checks for omitted build inputs.
- `workspace-mounts` — Use a synthetic profile in the case-insensitive Windows folder scenario. Mount behavior stays unchanged.

## Impact

`hull-core` owns the checks, the product and kit workflows, the packagers, shared tests and maintainer guidance. Six wrappers and ten kits adopt the relevant reference copies. The source cleanup also covers repository-specific material, including the validation report in `openspec-toolchain` and an archived dependency review in `hull-slate`.

The checks use local Git and Python. Local hook setup is explicit and repository-scoped. No runtime, authentication, network or installation behavior changes. This work does not publish a release or rewrite Git history.
