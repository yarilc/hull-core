## Why

On a Mac, `package_release.py --verify-archives` refuses every correct product
archive with `--hull-help did not print help/main.txt`. The product's Bash entry
dispatches macOS to `launcher/macos/entry.py`, which prints one macOS paragraph
and a blank line before `help/main.txt`, and the self-check requires exactly
`help/main.txt`. The v1.2.0 publication worked around it in the reference-only
tool: `allow_macos_help` in `tools/verify-published-release.py` wraps the
packager's `run_extracted` and drops the paragraph. `docs/propagation.md` tells
the operator to run the candidate self-check on Linux only. The packager is a
shared file, so its fix waited for the next work that takes a reference tag
(`open-items.md`, "Product release v1.2.0 follow-up"). The reference has
unreleased shared work for `hull-ref-21`, so the fix can ship with it.

## What Changes

- **The archive self-check knows the macOS help.** On a macOS host,
  `--verify-archives` requires that `--hull-help` exits 0 and prints:
  - one paragraph that starts with `<name> on macOS `;
  - a blank line;
  - then exactly the extracted `help/main.txt`.

  Any other output fails as before. On every other host the check is
  unchanged, so CI and the release workflow on Linux behave as today.
- **The workaround is removed.** `tools/verify-published-release.py` loses
  `allow_macos_help` and the platform branch of `load_packager`. On a Mac it
  runs the packager's own self-check unchanged. Its macOS tests move to the
  packager's shared tests.
- **Documentation:** `docs/propagation.md` drops the "Run it on Linux"
  restriction from the candidate self-check, and describes the macOS help rule
  once, for the packager. The verification tool's section no longer describes
  its own allowance.
- **Delivery:** the packager reaches the six wrappers with the next
  `hull-ref-*` and their adoptions. Tagging that reference and the adoptions
  stay separate work that waits for the user's request. The kits package with
  `package_kit.py` and are unaffected.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `github-releases`: the requirement "Extracted release archives are verified"
  states the help check on a macOS host: the macOS paragraph, then exactly
  `help/main.txt`.

## Impact

- **hull-core, shared with the wrappers through `.github/` and the shared
  tests:**
  - `.github/scripts/package_release.py`: the help check in
    `verify_product_tree`, and a platform parameter for tests;
  - `tests/test_release_packaging.py`: macOS cases, including one that runs the
    product's own macOS entry.
- **hull-core only:**
  - `tools/verify-published-release.py` and
    `tests/test_verify_published_release.py`: the allowance and its tests are
    removed;
  - `docs/propagation.md`, `docs/validation.md`, and the shared memory
    `openspec/workspace-history/memory/open-items.md`.
- **Unchanged:** the workflows (`ci.yml`, `release.yml`), which run on Linux,
  the product payload, the CLI of the packager and of the verification tool,
  and kit verification. No product changelog entry is needed, because
  `.github/` is outside the payload.
- **Validation:** the session runs on Linux. The macOS path is tested with the
  platform parameter and the product's own macOS entry with its Darwin dispatch
  forced. A real run on a Mac, of `--verify-archives` and of the verification
  tool, is follow-up after closure.
