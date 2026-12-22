# Release cycles

The continuous cycle takes work to `main` in each family repository. The
periodic cycle publishes one version of the seven Hull products when the
user asks for a release.

```text
Continuous: plan or maintenance -> verify in session -> merge -> push -> verify CI
                                                           |
Periodic: request -> update check -> verified main --------+
                                                           v
               common reference -> candidates -> smoke and CI -> tags -> publish
                                                                            |
                                         host runs <- published-asset check <-+
```

## Continuous cycle

Use an OpenSpec planned change when work changes the behavior a requirement
states. Examples include a new launcher option, a new Node.js line named by
`shared-runtime-base`, or a new provider host in a CLI's static inventory.
Prepare a proposal, delta specs, a design when needed, and tasks. Implement
and verify on a branch, record the results, and merge locally with `--no-ff`.
Archive the change on the user's request.

Use a maintenance update for admitted pins, reference adoptions and fixes to
tests, documentation or records that keep the stated behavior. Work on one
branch with edit commits, then a record commit and a `--no-ff` merge. Include
the changelog entry in the edit commit when required. An adoption follows
the reference checklist and applies the relevant deltas to the wrapper's
main specs. Use a planned change if the adoption needs a wrapper design
decision. Kits use their [kit release procedure](propagation.md#toolchain-kits).
See [adoption mechanics](propagation.md#2-adopt-the-tag-in-each-wrapper).

Both kinds of work follow the working-session rules in the
[`change-validation` spec](../openspec/specs/change-validation/spec.md).
Run the selector or adoption checklist and fix failures caused by the
work before merging. In each repository changed, add a dated subject to
`docs/validation.md` and record the commands and results, unavailable
checks with their reasons, and pending follow-up. Include the admission
table for a pin update. A missing session capability moves its checks to
the follow-up so the work can merge.

Use one `hull-ref-N` tag for shared work in a session. Put it on the last
merge of that work after the reference's pre-tag checks, and name it in
each piece of work's own record. Wrappers adopt it in the continuous cycle.
See [reference tagging](propagation.md#1-decide-whether-a-new-tag-is-needed).

The user pushes the local merges. The work is done when GitHub's `verify`
job passes on the pushed `main` commit containing it. Until the push,
record it as merged and awaiting the push. If CI fails after the push,
fix it in new continuous-cycle work and record the failure and fix.

### Pin batches

One update check can evaluate many inputs. Start it from the draft of
`tools/update-check.py check`, as
[Running a check](propagation.md#running-a-check) describes. Apply its
admitted pins on one branch per repository with one record and one
changelog entry per input. Keep held pins and record their pending
candidates and recheck times. When a requirement names a pinned or measured
version and the update preserves its behavior, update that version in the
main spec in place and identify each edited line in the record. See the
[update admission policy](propagation.md#updating-pinned-upstream-inputs).

Wrapper tests read the expected CLI version from its `Containerfile` build
argument or `.version`. A mismatch test uses a fixed or derived synthetic
version that differs from the current pin. The error identifies both
versions. A pin bump with its checksums and policy `tested` metadata then
needs no test edits.

### Changelog

In the merge that changes what a product ships, add an entry to
`## [Unreleased]` in its `CHANGELOG.md` under `Added`, `Changed` or
`Fixed`. Cover behavior, pins, setup and user guide instructions. A pin
entry names the previous and new versions. For an adoption, carry the
reference's applicable unreleased entries from the adopted range and
word them for the wrapper. Tests, CI, records, OpenSpec artifacts and
shared memory need no changelog entry.

## Product release

The user requests the release and chooses the same `X.Y.Z` for all seven
products. A product release needs no OpenSpec change.

1. Run a family update check for both groups, starting from the draft of
   `tools/update-check.py check` (see
   [Running a check](propagation.md#running-a-check)). Land the admitted pins
   through the continuous cycle before choosing candidates. Release with the
   current pins for held inputs and name them in the release record.
2. Bring every wrapper to the latest `hull-ref` tag and check parity
   alignment. This tag is the release's reference.
3. Set `VERSION` to `X.Y.Z` in each product. Move the contents of
   `## [Unreleased]` to `## [X.Y.Z]`, leaving an empty
   `## [Unreleased]` above it. The packager takes release notes from
   the versioned section, including entries carried by adoptions.
4. Package the candidate and run the operator smoke on `x86_64` and
   `aarch64`. Record setup, version and an offline session in
   `release-smoke.json`, and merge the record to `main`. See
   [candidate smoke](propagation.md#smoke-test-the-candidate-on-real-hosts).
5. On the pushed `main`, require a passing `verify` job for the exact
   commit to tag. Check the smoke record for both architectures. CI and
   the smoke are the release gate. Host runner modes are follow-up.
6. Publish the annotated `vX.Y.Z` tags once their candidates pass the gate.
   The release workflow packages, attests and publishes the assets. Run
   `tools/verify-published-release.py` against the published assets. See
   [CI and tagging](propagation.md#check-ci-and-tag) and
   [published-asset verification](propagation.md#verify-the-published-release).

In `hull-core` `docs/validation.md`, add a section
`Product release vX.Y.Z (date)`. Name the update check, reference tag and,
for each product, the candidate commit, CI run, smoke runs, tag, release
URL and published-asset check output. Mark blocked products as pending
with their blockers. Products that pass the gate can proceed.

### Host runs and patch releases

After the `vX.Y.Z` tags, run `tools/release-run.sh` once at the release's
reference tag on WSL and once on the macOS Podman Machine, with all modes
in full. Run `tools/adoption-run.sh` once per wrapper from the previous
product release's reference to this one, on WSL or the macOS Podman Machine
where the wrapper runs. List every run as pending in the release record, then
add its result by host. The record names the reference tags covered since the
previous release and resolves their pending host follow-ups. See
[reference host runs](propagation.md#releases) and
[wrapper host runs](propagation.md#5-follow-up-after-closure).

Fix a defect from these runs in the continuous cycle. For shared code,
tag the fix with a new `hull-ref` and have the wrappers adopt it. The fix
ships in a patch release when the user asks.
