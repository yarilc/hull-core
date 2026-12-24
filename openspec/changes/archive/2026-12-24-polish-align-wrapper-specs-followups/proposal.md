# Proposal

## Why

The last verification of `align-wrapper-specs` left four suggestions open
(`docs/validation.md`, "Change `align-wrapper-specs` (2026-12-23)", section
"Archive (2026-12-24)"). Each one makes a document, a requirement or the test
evidence say something false or incomplete:

- The shared security guide states that the runtime image installs no npm
  package. `hull-amber`, `hull-jade` and `hull-quartz` install their agent CLI
  with npm, so every adoption renders a false sentence into their
  `docs/security.md`.
- `hull-cobalt` and `hull-jade` keep the title "Case-insensitive YOLO
  environment values" for a requirement that only adds the agent's native
  flag. The case-insensitive validation moved to `container-launcher`
  "Approval bypass preference validation".
- `hull-slate` `container-session` still lets "an explicitly enabled service
  socket" be host-writable, although host Podman delegation was removed from
  the family. A YOLO scenario in the same file still compares "delegation
  settings".
- `container-launcher` "Session containers carry one ownership label" has a
  scenario, "Container under a pre-rename prefix", with no test of its own.

The fixed template must be in `hull-core` before `hull-ref-23` is tagged, so
that every wrapper renders the corrected guide when it adopts that tag.

## What Changes

- **Security guide.** `docs/templates/security.md.tmpl` "Included Tools &
  Image Pinning" lists the image's tools in words that hold for all seven
  images:
  - Node.js and npm come from the base image;
  - every npm package or agent CLI that an image installs comes from pinned
    inputs;
  - every session sets `EDITOR` and `VISUAL` to `nano`.

  `hull-core` re-renders its `docs/security.md`. A new case in
  `tests/test_render_docs.py` checks the sentence against the `Containerfile`
  of `hull-core` and of each sibling checkout, and against the launcher.
  `CHANGELOG.md` gets a "Fixed" entry.
- **Wrapper requirement titles.** `hull-cobalt` and `hull-jade` rename their
  `container-session` requirement to "Antigravity YOLO flag" and "Codex YOLO
  flag". Text and scenarios are unchanged.
- **`hull-slate` stale wording.** In `container-session`, "Physical bind paths
  and integration boundaries" drops the service socket from the host-writable
  paths. The "YOLO enabled" scenario of "YOLO switch" drops "delegation
  settings" from what equals a launch without YOLO.
- **Ownership label test.** A new case in `tests/test_launcher.py` covers
  "Container under a pre-rename prefix" in two ways:
  - with the container already listed;
  - with the container appearing behind a failed create, carrying only labels
    under a synthetic prior namespace.

  `tests/fake_podman.py` gains a setting for the labels of that container.
  `docs/launcher-contract.md` names the case among the phase 6 covering tests.
- **Records.** `docs/validation.md` in `hull-core`, `hull-cobalt`, `hull-jade`
  and `hull-slate`.
- **No tag and no image change.** No `Containerfile`, `AGENTS.md`, wrapper
  `docs/security.md`, `tools/update-inputs.json` or reference tag changes.
  `hull-amber`, `hull-opal` and `hull-quartz` are not touched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None in `hull-core`, so the change declares `skip_specs: true`. No reference
requirement governs the tool sentence of the security guide. The new test adds
evidence for a scenario that `container-launcher` already states.

The three wrapper edits are wording fixes to wrapper-owned capabilities, which
`tools/spec-classes.json` does not name. They change no behavior and are made
directly in each wrapper's main spec on its branch, as `align-wrapper-specs`
did (design D5).

## Impact

- **`hull-core`:**
  - `docs/templates/security.md.tmpl` and `docs/security.md`;
  - `tests/test_render_docs.py`, `tests/test_launcher.py` and
    `tests/fake_podman.py`;
  - `docs/launcher-contract.md`, `CHANGELOG.md` and `docs/validation.md`.

  `tests/test_launcher.py` and `tests/fake_podman.py` are shared files. They
  reach the wrappers with the template through the `hull-ref-23` adoptions.
- **`hull-cobalt`, `hull-jade`:** `openspec/specs/container-session/spec.md`
  and `docs/validation.md`.
- **`hull-slate`:** `openspec/specs/container-session/spec.md` and
  `docs/validation.md`.
- **Out of scope:**
  - the `ENV EDITOR=nano` and `VISUAL=nano` lines of four `Containerfile`s,
    left to the next routine image maintenance, because removing them changes
    the build inputs of four images;
  - a review of `hull-slate`'s "Physical bind paths and integration
    boundaries" against the storage classes (agent-writable guest caches and
    scratch), beyond the stale socket clause;
  - `hull-slate`'s generic "YOLO switch" title.
