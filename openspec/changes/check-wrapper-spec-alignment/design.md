# Design

## Context

See `proposal.md` for the motivation, and the three delta specs for the requirements.

**State on 2026-12-23:**

- **Repositories.** `hull-core` `main` is `6f8f8db`, one commit ahead of `origin/main`, and no change other than this one is active. All six wrappers pin `hull-ref-22` (`439f740`).
- **Spec changes after the tag.** Between `hull-ref-22` and `main`, the reference's main specs changed only in `session-container-engine` and `release-cycles`, through the archives of `align-nested-task-limit` and `drop-unguarded-vsock-control`.
- **What already holds the family equal.**
  - `tests/test_reference_copy.py` in each wrapper keeps a SHA-256 manifest of the shared files. `tools/propagate.py --apply` rewrites it with regular expressions.
  - `tools/parity.py` checks and syncs three texts across the checkouts: `table`, `block` and `section`. `sync` takes no item names.
  - Nothing compares specs.
- **Where spec deltas go today.** `tools/propagate.py` lists the range's reference changes in `range_changes()`. It marks `[not in target]` each delta capability for which the target has no main spec. `docs/propagation.md` asks for a three-way merge by hand of each delta that applies.
- **Rules that bound the design.**
  - Shared tests exercise shared modules only with the fixture profiles. The checkout checks in `tests/test_alignment.py` and `tests/test_agent_profile.py`, and the qualification gate, are the declared real readers (`REAL_READERS` in `tests/test_alignment.py`).
  - Shared files hold no agent identifier.
  - `tools/` is never copied to a wrapper.
  - Shared tests compile with Python 3.9.
- **Wrapper CI.** Wrapper CI runs `test_reference_copy`, `test_alignment` and the other listed unit modules, in a clone with no sibling checkouts.
- **Probe of 2026-12-23.** A scratch script compared each wrapper with the reference's main specs at `hull-ref-22`, using a first form of D2. The results are in the proposal's table.
  - With a `\w` boundary, `HULL_OPAL_NETWORK` was not normalized, because `_` counts as a word character. `hull-opal` then showed 38 different requirements instead of 10.
  - The reference itself writes the generic prefix `<P>_` in some requirements, for example in `dependency-mirror` and `macos-launcher`, where wrappers write their own prefix.

## Goals / Non-Goals

**Goals:**

- One comparison, written once and used in three places:
  - the wrapper's own check;
  - the family check from the workspace;
  - the adoption plan.
- Each wrapper can tell, offline and in CI, whether its product specs equal the reference at its pinned tag.
- An adoption cannot merge while a requirement the range changed is still untranscribed, or while an exception is stale.

**Non-Goals:**

- No automatic transcription or merge of spec text. Applying a change to a wrapper spec stays a reviewed edit.
- No comparison of `Purpose` sections or of requirement order.
- No check of the wrappers' own capabilities, such as `container-session`, `agent-authentication` or `rovo-dev-wrapper`. `align-wrapper-specs` decides their content.
- No check for the toolchain kits.

## Decisions

### D1. One class list in the reference, carried by the manifest

`tools/spec-classes.json` maps each capability of `hull-core/openspec/specs/` to `product` or `family`. A capability is classed by this test:
- `product`: it states behavior of the shipped product that a wrapper's own code or copies implement;
- `family`: it speaks for the family as a whole, through a procedure, a release, a reference tool or a family-wide contract.

Proposed classes:

| Class | Capabilities |
| --- | --- |
| `product` (22) | `container-isolation`, `container-launcher`, `container-setup`, `dependency-mirror`, `egress-traffic-log`, `guest-cache-management`, `host-ca-trust`, `macos-launcher`, `network-egress`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `runtime-image`, `session-container-engine`, `shared-launcher`, `storage-classes`, `toolchain-library`, `toolchain-state`, `windows-installation`, `windows-launcher`, `workspace-mounts`, `wrapper-help` |
| `family` (21) | `adoption-runner`, `change-validation`, `family-alignment`, `family-product-release`, `family-workspace`, `github-releases`, `mirror-validation`, `product-naming`, `reference-propagation`, `reference-release-adoption`, `release-cycles`, `release-runner`, `shared-runtime-base`, `test-selection`, `toolchain-kit-storage`, `toolchain-kit-windows-recipes`, `toolchain-releases`, `unit-test-runner`, `upstream-update-admission`, `upstream-update-check`, `wrapper-spec-alignment` |

The border cases, decided by the test above:
- **`provider-mode-guidance` is `product`.** It states what the shared setup shows every agent wrapper's operator. The reference has no provider mode, but its spec still states the shared code's behavior, as `network-egress` does for provider tunnels.
- **`github-releases` is `family`.** It states one contract "across every Hull repository" for the shared `.github/` files. `test_reference_copy` already holds the wrapper's copies equal.
- **`shared-runtime-base`, `mirror-validation` and `product-naming` are `family`.** They state a lockstep rule, a validation procedure and the family's names.
- **`wrapper-spec-alignment` is `family`.** The wrapper runs its check, but the rule speaks for the family.

The list stays in `tools/`, so it is never copied. A wrapper learns the classes from its manifest (D3). A reference test in `tests/test_parity.py` fails when a capability is unclassified, classed twice, or listed without a main spec. The test reads the list with `parse_classes` of `tests/spec_alignment.py`, so the list has one parser. `tools/test-areas.json` maps `openspec/specs/` to that test and to `test_alignment`, whose reference checkout check (D5) refuses a duplicate title in a product capability. A change that adds a capability or edits a main spec runs both.

**When `wrapper-spec-alignment` joins the list.** The class test refuses a listed capability without a main spec, so `tools/spec-classes.json` lists 20 `family` capabilities until this change is archived. The archive commit, which creates the main spec, adds `wrapper-spec-alignment` to `family`. Until then, a plan shows the change's `wrapper-spec-alignment` delta without `[not in target]`. A tag cut without the class would make `propagate.py` and `parity.py check specs` refuse it.

**Alternatives:**
- A class marker in each spec's text. It would put metadata into normative text and into the wrappers' copies.
- A list in each wrapper. That makes six lists to keep equal, and the result is the same in every wrapper.

### D2. Normalization version 1

A requirement block runs from its `### Requirement:` line to the next `### Requirement:`, `## ` or `# ` line. The title is the heading text after `Requirement:`. Normalization applies to the title and to the block:

1. **Replace the profile's values with placeholders, longest value first.** A value is replaced only where no ASCII letter or digit comes before or after it, so `HULL_OPAL_NETWORK` becomes `<PREFIX>_NETWORK`, and the display name `Pi` does not touch `Pipeline`. The substitutions are:

   | Profile value | Placeholder |
   | --- | --- |
   | `label_namespace` | `<LABELS>` |
   | `env_prefix` | `<PREFIX>` |
   | `wrapper` | `<WRAPPER>` |
   | `display_name` | `<DISPLAY>` |
   | each identifier with a `-`, and `name` | `<NAME>` |
   | each other identifier | `<IDENT>` |
   | `name` in title case, as in `c:\WORK\Hull-Core` | `<TITLE>` |

   Then the reference's generic `<P>` becomes `<PREFIX>`.
2. **Collapse whitespace.** Every run of whitespace becomes one space, and the ends are stripped.
3. **Digest.** The digest is the SHA-256 of the UTF-8 result, in hex.

The placeholders make the digests independent of the profile. The reference's digests at a tag are therefore the same for every wrapper, and a wrapper's text gets the same digest as the reference's when they differ only in names.

The module records `NORMALIZATION = 1`. Any change to these rules increases it, and a tag's manifest is always computed by that tag's module (D7).

**Alternatives:**
- Substitute the reference's names with the wrapper's, and compare raw text. The manifest would then differ per wrapper, and a reviewer could not compare two wrappers' exceptions.
- Fuzzy or semantic matching. It is not deterministic, and an exception digest needs an exact input.

### D3. The manifest: `openspec/reference-requirements.json`

```json
{
  "schema": 1,
  "normalization": 1,
  "tag": "hull-ref-23",
  "commit": "<40 hex>",
  "family": ["adoption-runner", "change-validation", "..."],
  "product": {
    "session-container-engine": {
      "Nested containers have no default task limit": "<sha256>",
      "...": "..."
    }
  }
}
```

The keys are normalized titles. The writer sorts keys and ends the file with a newline, so two runs write the same bytes. Only `tools/propagate.py --apply` writes it.

The manifest is a separate file, not a dictionary in `tests/test_reference_copy.py`, for three reasons:
- it is nested and has about 300 entries;
- both tools read it without regular expressions;
- it sits beside the specs it describes.

OpenSpec ignores files in `openspec/` other than its own; `hull-core` already keeps `openspec/workspace-history/` there. Task 1.1 confirms this for two JSON files.

### D4. The exception file: `openspec/reference-exceptions.json`

```json
{
  "schema": 1,
  "exceptions": [
    {
      "capability": "container-launcher",
      "requirement": "Offline is the default runtime mode",
      "kind": "variant",
      "reference": "<sha256 of the reviewed reference block>",
      "reason": "Provider mode is the setup default of <DISPLAY>; offline applies only when it is selected."
    }
  ]
}
```

- **`capability` and `requirement`** use the normalized reference title, so an entry reads the same in every wrapper that needs it.
- **`variant`** accepts any wrapper text under that title.
- **`omitted`** accepts the requirement's absence, and fails when the wrapper carries it.
- **`reason`** must be non-empty.
- **`reference`** must equal the manifest's digest, or the entry is stale.
- **Other entries that fail:** an entry for a requirement that is not in the manifest is unknown, and a `variant` whose text equals the reference is unneeded.
- **Missing file.** A missing file means no exceptions. An empty list is valid.

There is no `added` kind. A rule for one agent belongs in the wrapper's own capability, as `hull-opal` does with `rovo-dev-wrapper` and `hull-cobalt` with `agent-authentication`. This keeps model (a), which the user chose on 2026-12-23. An exception is the last resort: when a reference text is false for a wrapper only because the reference is a shell, `align-wrapper-specs` first tries to make the reference text agent-neutral.

### D5. A shared helper module, checked from `test_alignment`

`tests/spec_alignment.py` is a new shared file, listed in `SHARED_TESTS`. It parses specs, normalizes, digests, builds a manifest and compares a checkout with a manifest and exceptions. It returns departures as data. It takes the profile and the paths as arguments, reads no profile itself and holds no agent identifier, so it needs no entry in `REAL_READERS`.

`tests/test_alignment.py` gets a class with two kinds of tests:
- **The checkout check, with the real profile and the real `openspec/`.**
  - A checkout that holds `tests/test_reference_copy.py` is a wrapper, because only wrappers hold that file: there, the test requires the manifest and fails with every departure listed.
  - In `hull-core`, it only checks that each product capability parses with unique titles.
- **Mechanics tests.** They use the fixture profiles and synthetic specs in a private temporary directory, covering each departure kind and the normalization cases of the `wrapper-spec-alignment` spec.

`tools/parity.py` and `tools/propagate.py` load the module by path, as `parity.py` already loads `propagate.py`.

**Alternatives:**
- A new shared `tests/test_spec_alignment.py`. It would read the real profile, which needs a new exception to the fixture-profile rule. `test_alignment` is already the declared place for checkout checks.
- The check in `tests/test_reference_copy.py`. That file is rewritten per wrapper by regular expressions, and the reference would not run the comparison.

### D6. `parity.py check specs`

For each wrapper, the family check:
1. reads `REFERENCE_TAG` from `tests/test_reference_copy.py`, with the same pattern as `propagate.py`;
2. reads the reference's specs, profile and `tools/spec-classes.json` at that tag with `git show`. A tag without classes, which means `hull-ref-22` and older, uses the classes of the checkout it runs from;
3. builds the expected manifest with the module of that tag, or with the running checkout's module for a tag that has none, which means `hull-ref-22` and older (D7);
4. compares the wrapper's working tree, with its exception file;
5. compares the wrapper's manifest, when it has one, with the expected manifest.

For a different text, it prints the first three differing word spans, each cut to 80 characters, from `difflib` on the normalized words. The output is enough to find the requirement and see the kind of difference; the full text is in the two files.

`specs` joins `ITEMS`, so `check` with no names checks it too. `sync` ignores it: it takes no item names, and it keeps writing only the three texts.

The running checkout's classes let the check work at `hull-ref-22`, before any tag has classes. From the first tag with classes, the check uses that tag's classes, the same ones that `propagate.py --apply` writes into the wrapper's manifest. A capability reclassified on `main` therefore counts with its new class for a wrapper only once the wrapper adopts a tag that carries it, as in the wrapper's own check. Taking the running checkout's classes for every tag would report each tool-written manifest as differing, and would compare the wrapper with classes that its CI does not use.

**Alternative:** a `--check-specs` mode of `propagate.py`. `propagate.py` works on one target and one tag pair. The family view across six checkouts is the job of `parity.py`.

### D7. Each tag is described by its own module

`propagate.py` computes:
- the old tag's expected manifest, for the precondition, with the old tag's module;
- the new tag's manifest, for the plan and the applied run, with the new tag's module.

It loads each module from `git show <tag>:tests/spec_alignment.py` into a private module object. A tag with no module or no `tools/spec-classes.json` has no manifest. A wrapper on such a tag is accepted without one, so the first adoption with the check works (spec scenario "First adoption with the check").

The manifest written into a wrapper therefore always matches the module the wrapper receives with the same tag, and a normalization change can never mix versions. The code executed comes only from this repository's own tags, which the procedure already trusts for every copied file.

One loader in `propagate.py` serves both tools. It takes the repository to read from, because `parity.py` reads the workspace's `hull-core`, which its tests replace with a fixture. The comparison of two manifests, which both tools run, is also written once in `propagate.py`, and `parity.py` calls it.

### D8. An adoption reaches the tag's main specs, not the deltas

The source of truth for an adoption is the reference's main specs at the new tag. The plan's requirement work is the set of departures that the wrapper check would report against the new tag's manifest. An item is marked `range` when the reference block's digest differs between the two tags, including a block added or removed there, and `before` otherwise.

The listing of reference changes stays, for the record. It now marks a change that was still active at the new tag, which `propagate.py` reads from the new tag's tree. Such a change's deltas are not in the tag's main specs, so the adoption does not transcribe them. The requirement reaches the wrapper with the next tag, the same lag that the reference's own main specs had at that tag.

`docs/propagation.md` replaces "Apply each applicable reference delta" with these steps:
1. bring each listed requirement to the new reference text, by three-way merge with the wrapper's names;
2. or review its exception and update its digest;
3. then run the checklist, whose `test_alignment` now includes the check.

The procedure also asks to archive implemented changes before their tag. The release preparation of `hull-ref-23` archives this change and `share-runtime-cases` before the tag.

**Alternative:** check the transcription of each delta of the range. It cannot see departures older than the range, and a delta of a change archived after the tag has no stable reference text.

### D9. Rollout and the tag rule

This change modifies shared files but creates no tag.
- **The rule.** "Each shared change is tagged when it merges" asks for a tag in the session.
- **Why the tag waits.** The user deferred `hull-ref-23` until `align-wrapper-specs` closes the gaps (2026-12-23). The same deferral applied to `align-nested-task-limit` and `fix-hull-ref-20-adoption-defects`, whose shared fixes wait for the next `hull-ref-*`.
- **The record.** It states the deferral and its reason.

Sequence:
1. This change merges. `parity.py check specs` measures every wrapper against `hull-ref-22`. The record keeps the counts as the baseline of `align-wrapper-specs`.
2. `align-wrapper-specs` aligns each wrapper with `hull-ref-22`, until `check specs` exits 0. It writes the exception files, and adds the missing capabilities and requirements.
3. `hull-ref-23` carries this change, `share-runtime-cases`, `align-nested-task-limit` and `drop-unguarded-vsock-control`.
4. Each adoption writes the manifest. Its plan lists the `range` items of `hull-ref-22..hull-ref-23`, such as "Nested containers have no default task limit". The adoption transcribes them, and `test_alignment` turns the check on in wrapper CI already green.

Until step 2 ends, `parity.py check` with no item names fails on `specs`. The selector maps `AGENTS.md` to `check block section`, and no automatic step runs `check` without names, so nothing else breaks.

### D10. Verification in the session

- **Units.** `test_alignment`, `test_parity`, `test_propagate` and `test_areas` run through `tools/parallel_tests.py`. The record keeps what `python3 -I tools/select-tests.py` prints for the change, with its `map sha256`.
- **Python 3.9.** `tests/spec_alignment.py` and `tests/test_alignment.py` compile under Python 3.9, in a container from the pinned image the selector names.
- **Baseline.** `parity.py check specs` runs on the six wrappers. In the capabilities each wrapper already has, its counts of different, missing and extra requirements must equal the corrected probe's, which the proposal's table gives. Any other count is explained in the record. The missing product capabilities are listed apart.
- **Dry runs.** `propagate.py ../<wrapper> hull-ref-22 HEAD` runs as a dry run for each wrapper. Every wrapper must stay clean, and the requirement work must list "Nested containers have no default task limit" as `range`.
- **Mutations.** In a disposable clone of one wrapper:
  - copy the module and the check;
  - run `--apply` against a scratch tag;
  - break one requirement, one exception digest and the manifest;
  - confirm that the check fails each time.

Independent checks go to subagents on a cheaper, faster model, each with a prepared script, its own directory under `.scratch/check-wrapper-spec-alignment/` and its own log. Every report is checked against its log.

## Risks / Trade-offs

- [A product name that is also an ordinary word, such as a display name, is replaced inside ordinary prose] → Replacement needs non-alphanumeric boundaries, and both sides are normalized the same way. A false equality needs both texts to use the word in the same places, which is the equality the check is meant to find.
- [Wording that is legitimately different, such as shell against agent, fails the check] → The failure is loud and points to the requirement. `align-wrapper-specs` makes the reference agent-neutral where it can, and declares a variant where it cannot.
- [Large exception files hide drift] → Every entry needs a reason and the reviewed digest. An entry becomes stale on any reference change, and an unneeded entry fails.
- [A change archived after its tag leaves the wrapper's specs one tag behind its code] → The reference's own main specs have the same lag at that tag. The plan marks such changes, and the procedure asks to archive before tagging.
- [Code loaded from a tag runs in the maintainer's process] → It comes only from this repository's own tags, which the procedure already trusts for every copied file, and after the `hull-ref-12` integrity check.
- [`check` with no names fails until `align-wrapper-specs` ends] → No selector entry or automatic step runs it without names (D9). `docs/propagation.md` says so.
- [The manifest lets the wrapper check pass only after a correct `--apply`] → `parity.py check specs` compares every wrapper's manifest with the one computed from `hull-core`, so a hand-edited or stale manifest is found from the workspace.
