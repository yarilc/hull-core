## Context

See proposal.md, "Why". The current state that shapes the approach:

- `verify_product_tree` in `.github/scripts/package_release.py` runs
  `bash ./<name>.sh --hull-help` from the extracted tree through
  `run_extracted`, and compares stdout byte for byte with the extracted
  `help/main.txt`.
- The thin entry, identical in every wrapper, dispatches to
  `launcher/macos/entry.py` when `/usr/bin/uname -s` is `Darwin`. For
  `--hull-help` the macOS entry prints five lines built from profile values
  (`<name> on macOS uses the dedicated rootless Apple Silicon Podman Machine
  ...`), an empty line, then `help/main.txt`. It needs no Podman and no
  machine (`wrapper-help`, `macos-launcher`).
- `tools/verify-published-release.py` loads the packager of the `hull-core`
  checkout it runs from, never a wrapper's copy. On `darwin` it wraps
  `run_extracted` with `allow_macos_help`, which drops a first paragraph that
  starts with `<name> on macOS ` and otherwise leaves the output unchanged.
- The packager, `tests/test_release_packaging.py` and the thin entry are
  shared with the six wrappers. The kits package with their own
  `package_kit.py`, and the tool's kit mode runs nothing from an archive.
- Agent sessions run on Linux. No session can run the packager on a real Mac.

## Goals / Non-Goals

**Goals:**

- One help rule per host, owned by the packager, so `--verify-archives` gives
  the same verdict whether the operator, CI or the verification tool runs it.
- The macOS rule also proves that the archive's Darwin dispatch reaches the
  macOS entry.
- No change on Linux: same checks, same messages, same CLI.

**Non-Goals:**

- No exact match of the macOS paragraph's text. That text belongs to
  `launcher/macos/entry.py` and the `macos-launcher` and `wrapper-help` specs.
- No Windows rule. The self-check runs the Bash entry, which takes its macOS
  branch only when `uname -s` is `Darwin`; the PowerShell entry is not run.
- No new `hull-ref-*` tag and no wrapper adoption in this change.

## Decisions

### D1. The packager chooses the expected help from the host platform

`verify_product_tree` takes the platform, with `sys.platform` as the default,
and `verify_archives` passes it through as a keyword argument. On `darwin`
the expected stdout is a macOS paragraph, an empty line, then exactly the
extracted `help/main.txt`. On every other platform it stays exactly
`help/main.txt`.

- The product entry decides with `uname -s`. `sys.platform == 'darwin'` gives
  the same answer for every Python that runs on macOS, and the tool already
  uses it.
- The parameter lets the shared tests, which run on Linux, exercise both
  rules without patching `sys`.
- Alternatives considered:
  - *Accept either form on every host.* That would weaken the Linux check
    that CI and the release workflow rely on, and the tool's tests already
    show that a stray paragraph on Linux must fail.
  - *Run the self-check with the Linux path on a Mac.* The entry reads
    `/usr/bin/uname` by absolute path, so the packager cannot redirect it
    without changing the entry. It would also leave the macOS dispatch
    untested.
  - *Keep the allowance in the tool.* The operator's candidate check on a Mac
    would still fail, and `docs/propagation.md` would keep its Linux-only
    rule.

### D2. On macOS the paragraph is required, and it is recognized by its start

On `darwin`, stdout must split at its first `\n\n` into a first part that
starts with `<name> on macOS ` and a remainder equal to `help/main.txt`.
`<name>` is the archive's product name, already read from its stem. No
paragraph, a different start, extra or missing common help, or a non-zero
exit fails with the existing message `--hull-help did not print
help/main.txt` and the output.

- The tool's allowance was optional: output without the paragraph passed on
  a Mac. Requiring it turns the self-check into evidence that the extracted
  entry reaches `launcher/macos/entry.py` on a Mac, which is what the
  operator's smoke runs there.
- The start is the only fixed part of the paragraph. The rest names the
  default machine and environment variables from the profile, which the
  macOS launcher's own tests cover.
- The existing message stays, so the CI logs, the tests that match it and
  the tool's `self-check:` output keep their form.
- Alternative considered: rebuild the exact paragraph from the extracted
  profile. That copies the entry's text into the packager, and the copy
  would drift.

### D3. The workaround goes in the same change

`tools/verify-published-release.py` imports the packager of its own
checkout, so once the packager has D1 the tool's `allow_macos_help` and the
`platform` argument of `load_packager` are dead weight. Both are removed in
this change, and the docstring no longer mentions a macOS allowance. The
wrappers' copies of the packager are not involved: the tool never loads them.

- The two macOS tests of `tests/test_verify_published_release.py` move to
  `tests/test_release_packaging.py` and call `verify_archives(...,
  platform='darwin')`:
  - the product's own entry with its Darwin dispatch replaced by `true`,
    which runs the real `launcher/macos/entry.py` from the extracted tree:
    it passes on `darwin` and fails on `linux`;
  - synthetic entries: the paragraph followed by `help/main.txt` passes;
    other help, no common help, a different first paragraph, extra output, a
    non-zero exit and no paragraph at all fail.
- `test_release_packaging.py` is a shared test that builds its synthetic
  repository from the fixture root, which runs the checkout's own thin
  entry. The moved cases use only the fixture profile, as a shared test
  must.
- The tool keeps its other tests. `test_failed_self_check` still shows that
  the self-check runs after the checksum and attestation checks.

### D4. Delivery through the next reference tag

The change merges into `hull-core` `main` in the continuous cycle. The next
`hull-ref-*` carries it with the unreleased shared work already on `main`,
and each wrapper takes the packager and the shared test with its adoption.
The record and `open-items.md` name the pending inclusion. The wrappers have
no `github-releases` spec, so their adoptions transcribe no delta for it.
The packager is outside the product payload, so no product changelog entry is
needed.

## Risks / Trade-offs

- [A later edit to the macOS help changes its first words] → The Mac
  self-check fails on every product. The shared test that runs the real
  `launcher/macos/entry.py` through the packager fails in the same commit, so
  the edit cannot merge unnoticed.
- [The Darwin branch never runs on a real Mac in a session] → The forced
  dispatch test runs the real macOS entry. A real Mac run of
  `--verify-archives` on a candidate and of `tools/verify-published-release.py`
  on a published release is follow-up after closure.
- [Wrappers keep the old packager until they adopt the next reference] →
  Until then, a wrapper's own `--verify-archives` still refuses the macOS
  help on a Mac. The candidate self-check runs from each product's checkout,
  but a product release first brings every wrapper to the latest `hull-ref`
  tag (`docs/release-cycles.md`, step 2), so its candidates carry the fixed
  packager. Published-release checks use the reference's packager and are
  not affected. The record and `open-items.md` name the pending adoptions.
- [A stricter Mac check than the tool's allowance] → An archive whose entry
  does not reach the macOS launcher on a Mac now fails. That is a product
  defect the operator would otherwise only see in the smoke.

## Migration Plan

No migration. The CLI, the workflows and the archives are unchanged.
Rollback is a revert of the merge, which restores the allowance in the tool
together with the old packager.
