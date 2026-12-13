## Why

A Hull product release is checked only statically today:
- the packager compares archive members with the payload list and verifies documentation links;
- CI and the release workflow run `sha256sum -c`;
- the `v1.1.0` publication checked checksums, attestations and `VERSION` by hand, with an unversioned script in the workspace root.

Nothing runs the extracted archive, and no operator evidence from a real host is required before a product tag publishes. A payload that leaves out a file the code needs, as `openspec-toolchain` v1.0.0 did with `tools/bundle.py`, would publish unnoticed. The toolchain kits already require an operator smoke record for both architectures; the products, which carry the security boundary, do not.

## What Changes

- **Packaging refuses a payload that leaves out an imported module.** When a payload Python file imports a module that the checkout tracks outside `tests/`, `tools/` and `.github/`, and the payload does not hold that module, packaging fails and names both files.
- **New archive self-check: `package_release.py --verify-archives <dir>`.** It runs on the output of a packaging run or on downloaded release assets:
  - it verifies `SHA256SUMS` in Python;
  - it refuses links, absolute paths and `..` members, then extracts both formats with their file modes;
  - it requires identical trees;
  - from the extracted tree, it requires that every path of `setup/common.py --manifest` exists, that `bash ./<name>.sh --hull-version` prints `<name> <VERSION>`, and that `--hull-help` prints the archived `help/main.txt`.

  It needs no network, no Podman and no installation. The CI dry-run and the release workflow run it after packaging.
- **New operator smoke record for products: `release-smoke.json`.** It is modeled on the kits' record. An operator installs the extracted candidate archive on an `x86_64` host and on an `aarch64` host, and records three checks per architecture against the candidate commit:
  - `setup`: guided setup completes, including its sandbox smoke check;
  - `version`: the managed command prints `<name> <VERSION>`;
  - `session`: an offline `--hull-shell -c true` session exits 0.

  New `package_release.py` options:
  - `--check-smoke <tag>` validates the record; the release workflow runs it before packaging.
  - `--report-smoke` reports the record's state without failing; CI runs it.
- **BREAKING (release procedure):** a product tag without a valid smoke record for both architectures no longer publishes.
- **New reference-only tool: `tools/verify-published-release.py`.** It verifies published GitHub Releases of products and kits after publication:
  - it requires exactly the two archives and `SHA256SUMS`;
  - it verifies the checksums and the build provenance attestation of each archive for the repository's release workflow;
  - it reports the commit the tag peels to;
  - for a product, it runs the archive self-check on the downloaded assets.

  It replaces the workspace root's unversioned `fetch-hull-releases.sh`, which is removed.
- `docs/propagation.md` documents the operator smoke, the record and the post-publication verification in the product release procedure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `github-releases`:
  - packaging refuses missing imported modules;
  - CI and the release workflow run the extracted-archive self-check;
  - the release workflow requires a valid operator smoke record;
  - a new requirement defines the product smoke record.
- `family-product-release`:
  - candidate evidence includes the archive self-check and the smoke record;
  - published assets are verified with the versioned tool, including the self-check of the downloaded archives.
- `toolchain-releases`: published kit releases are verified with the same tool, covering assets, checksums, attestations and identical archive formats.

## Impact

- **hull-core, shared with the wrappers through `.github/`:**
  - `.github/scripts/package_release.py`;
  - `.github/workflows/ci.yml` and `.github/workflows/release.yml`.
- **hull-core, reference-only:**
  - new `tools/verify-published-release.py`;
  - `tests/test_release_packaging.py`;
  - new `tests/test_verify_published_release.py`;
  - `tools/test-areas.json`;
  - `docs/propagation.md`, `AGENTS.md` and `docs/validation.md`.
- **Wrappers:** they receive the shared files with the next `hull-ref-N` adoption, a separate change. From then on, each product needs its own `release-smoke.json` at release time. No wrapper is changed here.
- **Workspace root:** `fetch-hull-releases.sh` is removed. The extracted `hull-releases/` data stays.
- **Operators:** each product release needs a setup and an offline session on one `x86_64` and one `aarch64` host. The toolchain kits are unchanged; only their post-publication verification gains a tool.
