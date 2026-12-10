# Design

## Context

The shared packager collects the runtime manifest and a fixed set of guides. The rendered README already advertises the product guides from `agent/readme-notes.md`. Both GitHub workflows call the same packager and verify its checksums. The packaging test is shared through the reference inventory. See the [proposal](proposal.md) and [release contract delta](specs/github-releases/spec.md).

## Goals / Non-Goals

**Goals**

- Support navigation from the release README and its guides after extraction of either format.
- Make the current release dry-run diagnose broken documentation links offline on a single checkout.
- Preserve the current archive layout, runtime files, line endings, permissions and reproducibility.

**Non-Goals**

- Release version selection, tag creation for product releases and publication follow the separate release preparation plan.

## Decisions

### Select guides from the README and the existing common list

Keep the common `USER_DOCS` list and include flat `docs/*.md` guide targets linked from the rendered README. The README is the source of the wrapper guide list, so shared packaging code and tests can stay agent-neutral. Packaged guides include the Claude, Antigravity, Codex, Rovo Dev and OpenCode guides. Keep repository-only destinations explicit. The current set consists of the validation record, maintainer guides, spike reports, `network/README.md` and paths under `openspec/`. In particular, the README links to the Opal spike as evidence and to the core propagation guide for maintainers. Check selected guide paths stay within the checkout and preserve the existing payload exclusions.

### Use the build's source revision for repository-only links

Resolve relative targets from the referring document with archive path semantics. Keep links to payload members relative. For a known repository-only path, confirm the destination exists at the build commit and use the GitHub `blob` or `tree` URL with the commit ID, escaped path and original query or fragment. In CI use the GitHub repository context and checked-out commit. For local builds derive the repository from the GitHub origin and the revision from the checkout. Allow an explicit source identity for Git-less build inputs when conversion is needed. A link to a missing target fails with its source and destination. Treat existing external URLs as authored links and perform link checks without HTTP requests.

Transform the archive copy of each Markdown file once and share the resulting bytes between writers. The source copy retains checkout-relative navigation. Support the inline Markdown links and heading fragments used by release documents, including fragment-only links, and skip fenced examples and inline code. Validate link paths and headings against the members read from each archive. The existing `--output-dir` command runs the checks for both CI and release publication before reporting success.

### Correct source links that were already broken

Update the Opal guide's `docs/docs/validation.md` resolution and point the Opal setup and network contracts to capabilities that exist, using its local `rovo-dev-wrapper` spec and the existing core references where appropriate. Correct the stale Cobalt authentication, Slate desktop setup and Opal mirror headings in their local links. For historical links to the validation record, fix the fragment against the record that contains the cited evidence. Preserve the evidence text and keep the family parity tables synchronized.

## Risks / Trade-offs

- The new check can expose debt outside the five missing guides. Fix the source destination and verify it against the real checkout. A catch-all fallback could turn an accidentally omitted guide into a remote link.
- Repository metadata affects the archived documentation bytes. Use the same source identity and timestamp for repeatability tests and check the archived Markdown equality across formats.

## Migration Plan

Implement and verify the shared change in Hull core. Preview the candidate on the six sibling checkouts in isolated copies and record any wrapper-owned corrections needed. Land those corrections with normal reference adoption workflow and run the dry-run on every adopted candidate before the next product release. The resulting archives use the new behavior with the current version metadata.
