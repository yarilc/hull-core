# Design

## Context

- `tools/powershell.sh` picks the analyzer image in a fixed order: `HULL_POWERSHELL_IMAGE`, then the registered `powershell` toolchain image, then a fallback built from `tools/powershell.Containerfile`. It then runs `Import-Module PSScriptAnalyzer -RequiredVersion <pin>`. The fallback takes the version and hash only as build arguments from the script.
- The same pin, version 1.24.0 with SHA-256 `e86c97d4…`, appears four times: `tools/powershell.sh`, `.github/workflows/ci.yml`, `toolchain-kit/.github/workflows/ci.yml`, and the expectations in `tests/test_powershell_tool.py`. The wrappers get the hull CI file at adoption, and the kits get the kit CI file through `kit-ref-N`.
- `powershell-toolchain` v1.0.0 pins `PSSA_VERSION='1.25.0'` and `PSSA_SHA256='14e634c8…'` in `build.sh`, and passes them to its `Containerfile` as build arguments. Its build checks that hash against the PowerShell Gallery package, so the pair is already verified.
- `docs/toolchains.md` is rendered from `docs/templates/toolchains.md.tmpl` by `tools/render_docs.py`, in every Hull repository. A wrapper re-renders it with the renderer of the reference tag it adopts.
- Each kit's tests assert some README text, including the "`hull-ref-1+`" strings:
  - `tests/test_build_sh.py` in al2023, go, node, rocky9 and rust;
  - `tests/test_readme.py` in docgen.
- docgen and al2023 also assert that the duplicated residue is absent.
- Every Hull product has public releases since `v1.0.0`, except Opal, whose first release is `v1.1.0`. Schema 3 toolchain recipes arrived in `v1.1.0`.

## Goals / Non-Goals

**Goals:**
- The session PowerShell check works again with the released `powershell` toolchain.
- A test catches the next drift between the reference pin and the kit.
- The toolchain documentation describes only what exists and stays correct across kit releases.

**Non-Goals:**
- Tagging `hull-ref-16` and adopting it in the wrappers. The next reference release does that through the usual adoption procedure.
- New product or kit releases.
- Changing how kits are installed, for example making the release archive the primary path in kit READMEs. That is a separate decision.
- Editing historical records: `docs/validation.md` entries, archived changes and released CHANGELOG sections keep the text they had.

## Decisions

**D1. Move the pin up to 1.25.0 instead of shipping 1.24.0 in the kit.** The kit follows the "current upstream pins at release" rule of `toolchain-releases`, and 1.25.0 is that rule's result. Moving the kit back would need a kit release with a fresh smoke record. Moving the pin up touches only maintenance files. Alternative rejected: relaxing `-RequiredVersion` to a minimum version. The spec asks for an exact pin, and the check would then accept any future analyzer.

**D2. Make the kit's `build.sh` the source of truth for the kit side.** The test reads the single-quoted `PSSA_VERSION` and `PSSA_SHA256` assignments from the sibling `../powershell-toolchain/build.sh`, located next to the checkout as the other sibling tests do. It compares both the version and the hash. If the file exists but either assignment cannot be parsed, the test fails instead of skipping, so a refactor of the kit cannot silently disable the check. Alternative rejected: reading `/toolchains/index.json`. The index carries no analyzer version, and a session-only source would never run on a host.

**D3. Split the internal and the kit checks into separate tests.** One test always runs. It requires the same version and hash in:
- `tools/powershell.sh`;
- `.github/workflows/ci.yml`;
- `toolchain-kit/.github/workflows/ci.yml`.

A second test compares with the kit and skips with a reason when the sibling is absent. That keeps CI free of sibling checkouts, as `github-releases` and `toolchain-releases` require. The tests live in `tests/test_powershell_tool.py`, which already covers the script, so `tools/test-areas.json` already maps them.

**D4. Write the docs without version or count, and link the Releases.** The "Standalone Toolchain Repositories" section:
- drops the repository count and the analyzer version;
- removes the Ubuntu row;
- states that each kit publishes versioned GitHub Releases with verified archives, linking each kit's Releases page.

Kit versions stay out of the Hull docs, which a kit release would otherwise make stale.

**D5. Name product releases in kit compatibility notes, and only where a release matters.** Every public Hull release supports what the "`hull-ref-1+`" notes guarded: the macOS managed command, SELinux `Enforcing` support, Go `sumdb` mirrors, and the dependency mirrors. Those qualifiers are therefore removed, not translated. The OpenSpec kit's prerequisite becomes "Hull `v1.1.0` or later (schema 3 recipes)". The Go kit's build output drops ", hull-ref-1+". The kit tests switch from asserting the old string to asserting that no `hull-ref-` string is left in the README. The OpenSpec kit keeps a positive assertion for `v1.1.0`.

**D6. List the wrappers in one order.** Every kit README lists `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`, which is the order of `setup/family-paths.json`.

**D7. Distribute the CI file as `kit-ref-3`, as `kit-ref-2` was.** The order is:
1. change `toolchain-kit/.github/workflows/ci.yml` in hull-core;
2. commit, and tag `kit-ref-3` locally;
3. run `tools/propagate_kit.py` to copy `.github/` and regenerate each kit's `tests/test_reference_copy.py`;
4. run each kit's unit tests;
5. commit the README and test edits in each kit separately from the copy, so the copy commit matches the adoption pattern.

The operator pushes `kit-ref-3` and the kits, as before.

## Risks / Trade-offs

- **[1.25.0 reports new warnings in existing `*.ps1` files]** → Run `tools/powershell.sh` on hull-core and on every kit that has PowerShell files before tagging. Findings are fixed in this change, or recorded if a fix belongs to a wrapper.
- **[The wrappers keep CI at 1.24.0 until they adopt `hull-ref-16`]** → This is harmless, because their CI downloads its own pinned package. Their session check is hull-core's reference-only `tools/powershell.sh`, run against the wrapper checkout, so it works as soon as hull-core carries the new pin. Record the CI state in `docs/validation.md` as known.
- **[The published `v1.1.0` and kit `v1.0.x` archives keep the wrong text]** → Accepted. The next releases carry the fix. The Ubuntu row links to a repository that does not exist and misleads nobody into running code.
- **[A kit test that only asserts absence can pass on an emptied README]** → The existing positive assertions on commands and sections stay.

## Migration Plan

There is nothing to migrate for users. Rollback means reverting the commits and deleting the unpushed `kit-ref-3` tag. The kits pin `kit-ref-2` until they adopt `kit-ref-3`.
