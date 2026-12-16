# Design

## Context

The [Node.js update release record](../archive/2026-12-10-update-shared-node-22-security-base/release-record.md) identifies the seven clean candidate commits, their archive checks, and their local integration.

The seven repositories have identical CI and Release workflow files at the prepared commits. CI runs on `main` pushes and pull requests. The Release workflow starts on product tag pushes, calls the shared `verify` job, packages the tagged source, generates attestations, and publishes the GitHub Release.

### GitHub preflight on 2026-12-10

At 23:50 UTC the seven published `main` tips matched the archived candidates. Each linked run was a successful `main` push run for the exact SHA, with a successful `verify` job and `Release packaging dry-run` step.

| Product | Published `main` SHA | GitHub CI |
| --- | --- | --- |
| Core | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | [Run 48671604299](https://github.com/yarilc/hull-core/actions/runs/48671604299) |
| Amber | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | [Run 48671582793](https://github.com/yarilc/hull-amber/actions/runs/48671582793) |
| Cobalt | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | [Run 48671593489](https://github.com/yarilc/hull-cobalt/actions/runs/48671593489) |
| Jade | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | [Run 48671616880](https://github.com/yarilc/hull-jade/actions/runs/48671616880) |
| Opal | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | [Run 48671628634](https://github.com/yarilc/hull-opal/actions/runs/48671628634) |
| Quartz | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | [Run 48671638942](https://github.com/yarilc/hull-quartz/actions/runs/48671638942) |
| Slate | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | [Run 48671649225](https://github.com/yarilc/hull-slate/actions/runs/48671649225) |

Core published the same annotated `hull-ref-15` object as the local checkout, `8b405d619c0eb761663bb2ed1bb1697bc7307113`, peeling to `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. Its historical `hull-ref-12` tag peeled to `48fa126e3ee389b7012e8659591aa3aa975ce750`. The `v1.1.0` product tag was available in all seven repositories, and Opal had an empty public release history. Recheck availability immediately before pushing each product tag.

## Goals / Non-Goals

**Goals**

- Carry the verified candidate identity through remote integration, CI, tagging, and asset verification.
- Record enough GitHub evidence to resume a partially completed family publication.

**Non-Goals**

Native Podman rebuild, smoke, and qualification results are tracked under the existing host follow-up in the Node.js update and reference adoption records. The GitHub publication gate is the exact-SHA CI check in the propagation procedure.

## Decisions

1. **Check GitHub directly before making changes.** Compare live remote `main`, product tags and any existing GitHub Releases with the archived candidates. Use an authenticated Git transport and GitHub API or CLI with access to the release repositories, plus public endpoints for read checks. Record unavailable access as pending and preserve the local evidence.
2. **Resolve the shared dependency in Core first.** Core CI reads the historical inventory at `hull-ref-12`, which must peel to `48fa126e3ee389b7012e8659591aa3aa975ce750`. The wrappers adopt annotated `hull-ref-15` at `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. Reuse matching remote references and publish the verified local `hull-ref-15` tag when it is absent and its commit is reachable from published Core `main`. Resolve a missing historical inventory tag through the Core propagation procedure.
3. **Preserve the tested candidate where branch policy permits.** If the exact candidate is already reachable on published `main`, use it. If integration is needed, use the normal fast-forward or pull request path authorized by that repository's policy. If the operation lands a new SHA, review its diff against the prior candidate and repeat release metadata and both archive checks for the new revision. Record the SHA and artifact evidence before using its GitHub CI.
4. **Gate the product tags on the finished `main` run.** For each repository, record published `main` reachability and a successful `verify` job for the exact release SHA. Check the `Release packaging dry-run` step in that job. The later tag-triggered run is evidence of publication. It comes after approval of the source candidate through CI.
5. **Verify the publication through GitHub.** Use the existing tag-triggered workflow and check its outcome. Download the three named artifacts, check both archives against the published manifest, and compare the extracted contents with the prepared source, including metadata, the runtime pin, and user guides. Verify the attestations for all three artifacts against the owning repository, release workflow, and tagged source. Record the GitHub release URL, run URLs, annotated tag object and peeled SHA, and the published asset digests.

## Risks / Trade-offs

- Repository access can be unavailable or branch protection can require a review. Record the affected repository and resume through its normal GitHub workflow.
- Integration can produce a new commit or expose an unrelated remote change. Compare the candidate trees and retain the prior evidence until the final candidate is verified.
- A tag could exist before this change is applied. Require the existing tag to be annotated and to name the approved SHA for reuse. A conflicting ref blocks that product's publication.
- Product workflows can finish independently. Record the outcome per repository and resume the existing run or published release checks on matching refs. A failed Release job after a tag push remains pending until its artifacts and provenance pass verification.

## Migration Plan

Reconcile the seven candidates with GitHub and resolve the Core reference. Verify each eligible published commit and push its annotated product tag. Follow the Release workflows to completion and verify the downloaded deliverables. Keep the final statuses in this change's publication record. A retry starts by rechecking refs and the release record. Issues discovered after publication follow the repository's correction process with the published tag preserved.
