# Design

## Context

`ci.yml` runs `verify` for pull requests and pushes to `main`. `release.yml` calls the same workflow on the product tag and waits for it before packaging, attesting, and publishing. The full history fetched by the downstream `release` job is scoped to that job. Within `verify`, the `hull-core` host suite includes `RealSharedInventory.test_old_tag_inventory_is_readable`, which reads the tree and alignment inventory at `hull-ref-12`. The wrapper fallback suites run in single-repository checkouts and have no dependency on that tag.

## Goals / Non-Goals

**Goals**

- Use one checkout policy for all entry points into `verify`.
- Preserve coverage against the real historical inventory and make a missing repository prerequisite actionable.
- Use the existing GitHub Actions check and archive dry-run as evidence for publishing a product tag.

**Non-Goals**

- Historical retagging, product version bumps, and packaging format changes.

## Decisions

### Fetch history and tags at the start of shared CI

Set `fetch-depth: 0` on the existing SHA-pinned checkout in `.github/workflows/ci.yml`. Keep the event ref and commit selection under `actions/checkout`. This gives the host suite the historical objects in the job that consumes them, including when CI is called by the release workflow. The checkout already has `contents: read`.

An explicit shallow fetch of `refs/tags/hull-ref-12` also passed the focused test locally. That approach would tie the byte-identical workflow to a tag that only the reference tests consume. With the pinned checkout version, shallow `fetch-tags: true` enables Git's automatic tag following and the historical tag was still absent in the reproduction. [Pinned checkout implementation](https://raw.githubusercontent.com/actions/checkout/11bd71901bbe5b1630ceea73d27597364c9af683/src/git-command-manager.ts)

### Diagnose the prerequisite in the historical test

Have the historical test check the exact `refs/tags/hull-ref-12` tree before reading the inventory. On resolution failure, identify the tag and direct the maintainer to check `origin` and fetch the tag. Keep the existing inventory assertions and a failing exit status. The test owns the tag name, which keeps the shared workflow independent of reference-only inputs. A synthetic inventory fixture could cover parsing, while the actual tagged tree exercises compatibility with the inventory consumed by existing adoptions.

### Use the existing CI verdict in the maintainer procedure

Document two publication steps in `docs/propagation.md`. For reference adoption, check the tag on `origin` and compare the peeled commit with the trusted reference checkout. For a product release, enforce the pull-request `verify` check from GitHub Actions through branch protection or a ruleset. Before pushing the annotated product tag, check that its exact commit is reachable from published `main` and has a successful `main` CI run, including archive creation and checksum verification. The existing release workflow still runs CI on the tagged commit before publishing. The pre-tag check belongs to the maintainer procedure, and the merge check belongs to GitHub repository settings.

## Risks / Trade-offs

- Full checkout transfers more Git objects. Review checkout duration when recording the hosted CI result.
- A local historical tag can differ from the remote state. Compare `git ls-remote --exit-code origin 'refs/tags/hull-ref-12^{}'` with `git rev-parse 'refs/tags/hull-ref-12^{commit}'`. The locally verified commit is `48fa126e3ee389b7012e8659591aa3aa975ce750`. An absent ref requires a maintainer to publish the existing verified reference tag. A mismatch requires investigation before release.
- Applying branch protection before the repaired check has run could block rollout. Confirm the working `verify` check on GitHub before making it required where branch protection is still pending.

## Migration Plan

1. Validate the reference change in the working session and record selector results in `docs/validation.md`.
2. Verify the historical tag on the GitHub remote, confirm the repaired pull-request and `main` checks, and configure the required status check where needed. Create the next reference adoption tag through the normal procedure, then adopt the workflow in all six wrappers via `tools/propagate.py`, starting with dry runs.
3. Use the next planned product release to confirm that the reusable `verify` job completes before the publisher and that the published archives match `SHA256SUMS` and have provenance attestations.

## Checkout Reproduction

The exploration used scratch checkouts of commit `2353e88b39ef9af0ae821ddd0fb86bb99693eb6f` on Linux aarch64 with Git 2.39.5 and Python 3.11.2. In each fresh repository, `origin` pointed to the local reference checkout. The test command was `python3 -m unittest tests.test_propagate.RealSharedInventory.test_old_tag_inventory_is_readable`.

| Fetch in a fresh checkout | Result |
| --- | --- |
| `git fetch --depth=1 --no-tags origin 2353e88b39ef9af0ae821ddd0fb86bb99693eb6f` | The tag was absent and the test failed with `Not a valid object name hull-ref-12`. |
| `git fetch --depth=1 origin +2353e88b39ef9af0ae821ddd0fb86bb99693eb6f:refs/remotes/origin/main` | The tag was absent and the test failed in the same way. |
| `git fetch origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/*:refs/tags/*'` | The historical tag resolved and the test passed. |

The direct HTTPS query for the GitHub tag returned proxy HTTP 502. Remote tag presence and hosted workflow results remain follow-up checks.
