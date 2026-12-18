# Design

## Context

See `proposal.md` for the motivation. The current state:

- **The pinned inputs.** The family selects third-party software in several places:
  - each wrapper's `Containerfile` pins an agent CLI by version and checksum;
  - every image uses a base pinned by digest, such as `node:22-bookworm-slim`;
  - `hull-core` pins auxiliary images, for the proxy, the guard compiler, the session engine, ShellCheck, PowerShell and the test samples;
  - each kit pins its components in its recipes, and its base images by digest;
  - `docgen-toolchain` pins Python packages in `image/requirements.lock`;
  - all seventeen repositories pin three GitHub Actions by commit.
- **No written rule.** The wrappers' validation records apply "the newest stable release at least 72 hours old", but no spec, guide or memory entry states it. The `toolchain-releases` spec asks kits for "the latest available patch release". The `runtime-image` requirement "Pinned input updates follow explicit maintenance" describes how to change a pin, not how to choose the release.
- **Stale procedure text.** The procedure that `runtime-image` requires lives in `docs/validation.md`, "Updating pinned image inputs". It still names `CLAUDE_CODE_VERSION`, `OPENSPEC_VERSION` and `CLAUDE_CONTAINER_MAINTENANCE`, which the reference image no longer has.
- **The family workspace block** is the only text that every agent of the family reads. `tools/parity.py sync` copies it from `hull-core`. The requirement "The block states the workspace rules" is close to the 500-character limit, so the new rule gets a requirement of its own, as the shared memory rule did.
- **Evidence from the check of 2026-12-18**, at 14:17 UTC:
  - an age-only rule at 36 hours picks Claude Code 2.1.351, although 2.1.352 fixes regressions from 2.1.348 and 2.1.349;
  - OpenCode 2.6.0 reaches 36 hours that evening, after 2.6.1, 2.6.3 and 2.6.4 shipped within 27 hours of it;
  - ACLI 1.3.43 and Antigravity 1.6.0 were published on 2026-12-17;
  - the guard compiler's Alpine 3.20 has been out of support since 2026-04-01;
  - the three pinned GitHub Actions run on Node 20.

## Goals / Non-Goals

**Goals:**
- One policy that every repository of the family applies to every pinned input, readable by any agent from the block.
- Choices driven by what vendors published after a release, not only by its age.
- An emergency path that is always open for security and critical fixes, and that cannot quietly become a shortcut.
- Records that let a later check see why a version was taken or skipped.

**Non-Goals:**
- No tool finds candidates or enforces the conditions. The dry run's scratch scripts are not kept. A later change may build a tool on the record format.
- No pin changes in this change. The updates that the dry run finds follow in their own changes.
- No change to how a wrapper or kit applies a pin: rebuilds, endpoint inventories, policy revisions, smoke records and adoptions keep their own procedures.
- No per-repository copy of the policy. The wrappers and kits get the block rule only.

## Decisions

### D1. One family-wide capability, applied by review

The policy is a new capability, `upstream-update-admission`, in `hull-core`, as `family-workspace` and `toolchain-releases` already are. Its requirements bind every family repository.

**Alternatives:**
- **Per-repository specs.** Rejected: seventeen copies would drift.
- **A checking tool.** Rejected for now. The sources differ widely: npm, GitHub releases, vendor update manifests, OCI registries, PyPI and the PowerShell Gallery. The hotfix and relevance judgments need a reader of changelogs. A tool can come later, on top of the record format of D9.

### D2. Order of the conditions

```
 releases after the current pin
        |
        v
 [stable channel] --no--> excluded (pre-release, faster channel)
        |                         |
        v                         +--> emergency path? (D7)
 [not withdrawn] --no--> excluded
        |
        v
 [>= 36 h public] --no--> pending: "candidate at <time>"
        |
        v
 [no younger fix] --no--> excluded: fall back to an earlier
        |                 release free of the defect, or hold
        v
 [review passed] --no--> excluded or held, with the reason
        |
        v
 newest such release = admitted (or hold the pin)

 every check also:  emergency scan (D7)  +  support report (D8)
```

The mechanical conditions come first, so the review reads only what can still be admitted. The review still reads every release up to the newest one: the younger releases are where hotfixes show up.

### D3. The vendor's stability channel comes first

When a vendor runs a channel that it promotes only after a soak, that channel holds knowledge of regressions that a check cannot rebuild. Examples are Claude Code's `stable` dist-tag and LTS lines such as Node.js 22 and 24, PowerShell 7.6, Temurin 21 and Ubuntu 24.04. The policy follows such a channel.

- **Effect on Claude Code.** On 2026-12-18 it gives 2.1.345. The old practice gave 2.1.347, and an age-only rule 2.1.351.
- **Lag.** The channel can trail by a week or more. The emergency path of D7 covers security and critical defects in that gap.
- **Other inputs.** Codex, Pi, OpenSpec, OpenCode, the Antigravity manifest and ACLI publish one channel, so the remaining conditions apply to it. ACLI's `-stable` suffix marks its final builds, not a separate channel.

**Alternative:** follow `latest` with a soak. Rejected, because it ignores the vendor's own regression filter.

### D4. Thirty-six hours, measured conservatively

- **Why 36 hours.** The tools in the family are widely used, so severe problems tend to surface, and get withdrawn or hotfixed, within the first day. Thirty-six hours adds half a day for time zones and weekends. The same delay also narrows the window in which a compromised publish can reach a pin.
- **Which time counts.**
  - The publication time on the source: npm `time`, the GitHub `published_at`, or the artifact's `Last-Modified`.
  - For an image digest, the registry's push time, for example Docker Hub's `tag_last_pushed`, or the image's `created` time when no push time is reported.
  - When sources disagree, the later time counts, because a re-upload or late tag move restarts the clock.

**Alternative:** keep 72 hours. The user chose 36. Age alone is not the safeguard: D5 and D6 carry most of the weight.

### D5. "Settled" is read from changelogs, not from release frequency

A candidate is excluded when a younger release fixes a defect that meets three conditions:
- it affects the family's use;
- the candidate carries it;
- it came in after the current pin.

The same applies when the younger release presents itself as a hotfix of the candidate.

- **Defects already in the pin.** A defect that the pin already carries does not exclude a candidate: moving does not make it worse.
- **The family's use** is what a wrapper or kit runs: the CLI and its terminal interface in a Linux container, headless runs, the toolchain commands, the image's packages. It excludes desktop applications, browser extensions, IDE plugins and other operating systems. The record states the reason whenever relevance decides.
- **On exclusion** the check falls back to the newest earlier release free of the defect, or keeps the pin until the fix itself is admitted.

**Alternative:** require the release line to stay quiet for 36 hours. Rejected: Claude Code ships almost daily and would never settle. A burst of releases is still a signal: the review reads every release in it as a possible hotfix.

### D6. What the review reads, by kind of input

| Input | Sources |
| --- | --- |
| Agent CLI | GitHub releases or `CHANGELOG.md`, the vendor's docs and known issues, security advisories (GHSA) |
| Image digest of the same tag | The distribution's notices (Debian DSA/DLA, Ubuntu USN, Amazon Linux ALAS, Rocky RLSA, Alpine secdb) and the image's version labels |
| Language toolchain | The release notes and the security page of Go, Rust, Node.js, CPython or python-build-standalone, Temurin and Maven |
| Locked package, GitHub Action | The changelog or release notes. For an Action, also its `runs.using` runtime |
| Engine, ShellCheck, PowerShell | The release notes and the vendor's security advisories |

The review's findings feed the obligations each input already has, such as a wrapper's endpoint inventory and policy revision, or a kit's `CHANGELOG.md` and smoke record. The policy adds no second inventory.

### D7. The emergency path

- **What counts.** A release that fixes a security vulnerability, or a critical defect: a crash at startup, data loss, broken authentication or a broken installation. It must affect the family's use of the current pin. A withdrawn current pin also enters this path.
- **What it waives:**
  - the 36 hours;
  - the absence of a younger fix;
  - the stability channel.
- **What it keeps:**
  - general availability;
  - no withdrawal;
  - the review;
  - confirmation by a vendor source other than the package registry: a GHSA, a CVE record, a security page, or release notes in the vendor's repository.
- **Why independent confirmation.** An attacker who takes over a registry account can publish a release and its metadata, but rarely a matching advisory in another channel. That keeps the path from becoming a shortcut for a compromised publish.
- **Record and recheck.** The record names the defect, the source and the waived conditions. A recheck once the release is 36 hours old is recorded as a pending follow-up in the same record. If it finds a withdrawal or a fix of the fix, a new emergency check runs.

### D8. Support windows

Each check reports release lines that are out of security support, or that lose it within 180 days. Six months leaves time for a planned change across a reference release and the adoptions. Long-term support by the vendor or the distribution counts, so Debian 12 is supported until 2028-06-30 through Debian LTS. Dates come from the vendor's own lifecycle page. An aggregator such as endoflife.date may serve as the index, but the record names the vendor page. On 2026-12-18 the report would list:
- Alpine 3.20, past its end of support;
- Node.js 22, until 2027-04-30, inside the window.

### D9. Where the procedure and the records live

- **Procedure.** A new section "Updating pinned upstream inputs" in `docs/propagation.md`, the maintainer guide of `hull-core`.
  - The release packager already treats `docs/propagation.md` as a source-only document, so the archives do not change.
  - The wrappers and kits have no `docs/propagation.md`, so the block names `hull-core`'s.
  - The section holds:
    - the conditions of D2 to D8, with the worked examples of 2026-12-18;
    - the sources of D6;
    - the record template;
    - the reference's own build steps from the `runtime-image` requirement: maintenance authorization, rebuild, setup or requalification, and a dated record. Their names are current.
- **Old procedure section.** The stale section in `docs/validation.md` becomes a two-line pointer to the new section. Its heading stays, because the reference `Containerfile` comment cites the procedure in `docs/validation.md`, and changing the `Containerfile` would change the image inputs. Dated records stay untouched.
- **Wrappers' own procedure sections.** `hull-amber`, `hull-opal`, `hull-jade`, `hull-cobalt` and `hull-quartz` each have an "Updating pinned image inputs" section, and `hull-slate` cites one from its `Containerfile`. These sections say how to apply a pin in that wrapper, and they stay. The first pin-update change of each wrapper adds one line there that points to the policy. Doing it here would touch rendered user documentation in six wrappers for a pointer that the block already gives.
- **Records.** A check of one repository goes to that repository's `docs/validation.md`. A family-wide check goes to `hull-core`'s.
  - The template is one table per input: current pin, releases considered with their times, exclusions with conditions, sources, decision, and pending times.
  - It also has a support-window list and an emergency list.
- **Block rule.** One bullet, after the shared-memory bullet:

  > - Pinned upstream inputs (agent CLIs, images, kit components, locked
  >   packages, GitHub Actions) change only to a release that the update
  >   admission policy admits: see "Updating pinned upstream inputs" in
  >   `hull-core/docs/propagation.md`.

### D10. A dry run as the closing evidence

The change closes with one family-wide check on the day of implementation.
- **Scope.** It covers every pinned input of the seventeen repositories and is recorded in `hull-core/docs/validation.md`. It changes no pin.
- **Why.** It shows that the procedure can be followed end to end, and it gives the follow-up changes a starting point.
- **How.**
  - The queries run from prepared scripts under `.scratch/define-update-admission-policy/`.
  - Haiku subagents may work by input group, one script, scratch directory and log each. Every report is checked against its log.
  - The changelog judgments of D5 and D7 stay with the main agent.
- **Network.** The check needs direct HTTPS egress to the registries and vendor sites. In an offline or mirror session it is recorded as unavailable in the session. The npm mirror's 4 MiB index limit rejects the metadata of `@openai/codex` and `opencode-ai`, so a mirror session cannot replace direct egress.

## Risks / Trade-offs

- [Agents judge relevance and hotfixes differently] → The record names the sources, the defect and the reason for each exclusion, and the guide carries worked examples. A later check can see and correct a judgment.
- [A vendor publishes no or thin notes] → The candidate needs the comparison the input's own procedure provides, such as a wrapper's static endpoint inventory, or the pin stays.
- [The stability channel lags behind fixes] → The emergency path covers security and critical defects. Other fixes wait for the channel.
- [Publication timestamps can be wrong or move] → The later time counts, and the record names the source of each time.
- [The emergency path is used to skip the soak] → It requires a family-relevant defect, independent vendor confirmation, a record of the waived conditions and a recheck.
- [GitHub's unauthenticated API allows 60 requests an hour] → The dry run batches its queries and reads raw files where possible. A query that hits the limit is retried later, not guessed.
- [The support report creates work at once: Alpine 3.20, Node.js 22] → Intended. Each line move gets its own change, and the report only schedules it.
