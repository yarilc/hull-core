# Proposal

## Why

The six Hull products publish verified GitHub Releases, with reproducible archives, checksums and build provenance, from a tag-triggered workflow. The ten toolchain kits have only a `VERSION` file, a changelog and a local metadata test. They have no CI, no release workflow and no published artifacts. Their `v1.0.0` tags are not created yet and their `main` branches are not pushed, so the kits can start with `v1.0.0` already published as a verified GitHub Release.

## What Changes

- Add a shared kit release kit in `hull-core`: a kit CI workflow, a kit release workflow, and a kit packager script. The packager builds a deterministic source archive of a kit in `.tar.gz` and `.zip` formats, plus `SHA256SUMS`.
- Distribute the shared files to the ten kits as a byte-identical reference copy, pinned by a new annotated `kit-ref-N` tag series in `hull-core`. Each kit gets a `tests/test_reference_copy.py` that checks the tag, the commit and the SHA-256 of every copied file.
- Kit CI runs on every push to `main` and every pull request. It runs static checks, release metadata validation, the packaging dry-run, ShellCheck, PSScriptAnalyzer and the kit's host unit tests.
- Smoke tests are run by an operator in real Hull sessions on x86_64 and aarch64, not on GitHub: the kits' smoke scripts need a session, and the systemd kits need an operator to confirm systemd support. The operator records the result for the release candidate in a versioned `release-smoke.json` in the kit.
- The kit release workflow runs when a `vX.Y.Z` tag is pushed. It runs the CI gate, checks that `release-smoke.json` confirms passing smoke on both architectures for this version and for a commit whose tree differs from the tag only in that file, then packages, attests and publishes the GitHub Release. Mirror smoke tests stay manual and outside the gate.
- Branch rules on the ten kits require the CI `verify` check for merges into `main`.
- Publication order: hull-core and the ten kit `main` branches, including the local `release-toolchains-v1-0-0` commits, are pushed together once this change is implemented. The `v1.0.0` kit tags are pushed after kit CI passes on published `main`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-releases`: adds the kit CI workflow, the tag-triggered release workflow, the recorded operator smoke confirmation, deterministic kit archive packaging, the `kit-ref-N` reference copy, and verified publication. The release tag requirement changes: smoke evidence on both architectures is the operator record checked by the release workflow. Its TBD Purpose is replaced after archive, since a delta cannot change the Purpose of an existing spec.

## Impact

- `hull-core`: new shared kit files for CI, release and packaging, with tests; `docs/propagation.md` gains the kit reference procedure; new `kit-ref-1` tag.
- The ten kit repositories: new `.github/` tree, `tests/test_reference_copy.py`, README release and download guidance, and a CHANGELOG note on the release mechanism (folded into `1.0.0`).
- GitHub: Actions on ten repositories (`ubuntu-24.04` runners only), branch rules, and public Releases with attestations. These are outward-facing steps and each one waits for explicit user approval.
- Pending work from `release-toolchains-v1-0-0` (push, x86_64 smoke, `v1.0.0` tags) moves into this change.
