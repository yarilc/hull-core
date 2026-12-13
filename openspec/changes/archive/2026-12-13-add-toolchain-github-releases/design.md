# Design

## Context

- The Hull release machinery (`.github/workflows/ci.yml`, `release.yml`, `.github/scripts/package_release.py`) derives its payload from `setup/common.py --manifest` and `launcher/`. Kits have neither, so the packager cannot be reused as is.
- The kits have no `.github/` tree. Each one has `VERSION`, `CHANGELOG.md`, `tests/test_release.py`, `build.sh`/`build.ps1` and kit-specific trees: `recipes/`, `mirrors/`, a `Containerfile`, `image/` and a `Makefile` (docgen), or `bundle/` (openspec).
- Kit unit tests run with `python3 -m unittest discover -s tests`, except docgen, which uses pytest.
- Kit smoke scripts (`tests/smoke-*.sh`, `tests/smoke.sh`) expect to run inside a sandbox session: they find the toolchain under the read-only `/toolchains` library and run offline. al2023 and rocky9 boot a systemd image with podman.
- This session has no SSH client and no `gh`. Pushes and GitHub settings are done by the user from a host with write access. Public reads go through HTTPS and the REST API.

## Goals / Non-Goals

**Goals:**
- One generic packager and one pair of workflows that work unchanged for all ten kits.
- Machine-checkable proof that an operator ran the offline smoke tests in Hull sessions on both architectures for the exact code being released.

**Non-Goals:**
- Prebuilt toolchain prefixes or container images as release assets.
- Running any smoke test on GitHub. The smoke scripts need a real Hull session, with rootless podman for the image kits, and systemd support needs operator judgement.
- Changing `setup/toolchains.py` or how sessions install kits.

## Decisions

### Shared files live under `toolchain-kit/` in hull-core

The source copies live in `hull-core/toolchain-kit/.github/{workflows,scripts}/`, mirroring their paths in a kit. hull-core's own `.github/` stays the Hull product workflow. Alternative: put the kit files in hull-core's `.github/`. Rejected, because the Hull and kit workflows differ and would collide.

hull-core tests the packager against fixture kits (`tests/test_kit_packaging.py`): determinism, exclusions, executable bits, LF, link rewriting and failures.

### Payload from `git ls-files` minus fixed exclusions

`package_kit.py` packages every file tracked at `HEAD` except `tests/`, `openspec/`, `.github/` and `tools/`. A kit can add more exclusions or keep files with an optional `release.json`: `{"exclude": [...], "include": [...]}`. `include` wins over the default exclusions, for example for a `tools/` script the README tells operators to run.

The archive root is `<kit>-vX.Y.Z/`. Timestamps are `SOURCE_DATE_EPOCH`, with fixed owner, group and ordering. Text files must already be LF, and the packager refuses CRLF.

Link handling reuses the logic of Hull's `package_release.py`, adapted. Local links to files in the payload stay local. Links to repository-only files are rewritten to `https://github.com/yarilc/<kit>/blob/<sha>/<path>`. Missing targets fail the build.

Alternative: a per-kit manifest of included files. Rejected, because ten manifests drift from the README.

### CI: one workflow, kit-aware by detection

`ci.yml` detects the test runner. It uses pytest when the kit has `conftest.py` or a `[tool.pytest]` setting (docgen); otherwise it runs `python3 -m unittest discover -s tests -v`. ShellCheck runs on `git ls-files '*.sh'` plus extensionless files with a bash shebang. PSScriptAnalyzer runs on `*.ps1`. The PowerShell tests in `tests/build_ps1_tests.ps1` run with `pwsh` on the runner.

The job is named `verify`, matching the Hull check name used in branch rules.

### Smoke evidence: operator record checked by the workflow

`release-smoke.json` at the kit root:

```json
{"version": "1.0.0",
 "runs": [{"arch": "x86_64", "commit": "<40-hex>", "date": "2026-12-12",
           "operator": "<name>", "host": "<free text>",
           "tests": {"tests/smoke-go.sh": "pass"}},
          {"arch": "aarch64", "...": "..."}]}
```

`release.json` lists the required offline tests under `"smoke"`. `package_kit.py --check-smoke vX.Y.Z` validates the record:
- the version matches;
- for each architecture there is a run whose `commit` is an ancestor of `HEAD`;
- `git diff --name-only <commit> HEAD` lists only `release-smoke.json`;
- every required test is `pass`.

The two architectures may name different commits if both satisfy the diff rule. The check needs full history, which CI already fetches.

Operator flow: run the smoke tests on the candidate on both hosts, add the runs, commit only `release-smoke.json`, push, wait for CI, then tag. A CI dry-run of `--check-smoke` on `main` reports whether a record is valid for the current `VERSION`. It is informational: CI does not fail when there is no record yet.

Alternatives considered:
- A Markdown validation log. Rejected, because it is not machine-checkable.
- Pinning the record to the tagged commit. Rejected, because committing the record changes the SHA.
- Smoke on GitHub runners. Rejected by the user: it needs a full Hull session on the runner, and systemd confirmation stays with an operator.

The record is excluded from the archive.

### `kit-ref-N` reference copy

`tests/test_reference_copy.py` in each kit follows the Hull pattern: a `REFERENCE_TAG`, a `REFERENCE_COMMIT` and a `MANIFEST` of SHA-256 values. When the sibling `hull-core` checkout is present, it also compares against the tag. `.github/` is a closed directory: an extra file there fails the test.

`kit-ref-1` is created on the hull-core commit that adds `toolchain-kit/`. `docs/propagation.md` gets a "Toolchain kits" section.

## Risks / Trade-offs

- [The record is hand-edited and could claim a pass that never happened] → It is an operator attestation, not a proof; the commit, the date and the operator name make it auditable, and Git history shows who committed it.
- [The operator lacks an x86_64 or aarch64 host] → The kit is not released until both are confirmed; there is no partial release.
- [pwsh is missing on the runner] → Install the pinned PowerShell release in the workflow.
- [A large push of eleven repositories at once] → Push hull-core and the `kit-ref-1` tag first, then the kits, then watch CI. Tags come only after every `main` is green.

## Migration Plan

1. Implement and test in hull-core, tag `kit-ref-1` locally.
2. Copy into the kits, update README and CHANGELOG, and commit locally.
3. The operator runs the smoke tests on x86_64 and aarch64 and commits `release-smoke.json` in each kit.
4. With user approval, push hull-core, `kit-ref-1` and the ten `main` branches, then set branch rules.
5. Once CI is green and the record checks out, push the `v1.0.0` tags one kit at a time. Verify each release (assets, checksums, attestations) before the next.

Rollback: delete a failed draft release and its tag before anyone consumes it, fix the issue, and retag. After publication, ship `1.0.1` instead of moving a tag.
