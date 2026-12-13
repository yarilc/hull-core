## Why

The PowerShell check in `tools/powershell.sh` is broken in every session that has the released `powershell` toolchain. The script selects the registered toolchain image first and enforces its pinned analyzer, PSScriptAnalyzer 1.24.0, while `powershell-toolchain` v1.0.0 ships 1.25.0. `Import-Module -RequiredVersion 1.24.0` therefore fails closed (verified on 2026-12-13: `bash tools/powershell.sh .` exits 1 with "no valid module file was found"). The CI workflows of hull-core, the wrappers and the kits still use 1.24.0, so the pin no longer matches the analyzer the family ships.

The toolchain documentation has also drifted from the released family, and the drift is already in the published `v1.1.0` archives:

- `docs/toolchains.md`, rendered in all seven Hull repositories, lists an `ubuntu-24.04-systemd-toolchain` repository that does not exist. It also counts "eleven" repositories where there are ten, and names PSScriptAnalyzer 1.24.0.
- The kit READMEs list the wrappers without `hull-opal`.
- The kit READMEs, and the Go kit's build output, still state compatibility as "`hull-ref-1+`", which is rename residue. Sometimes the text is even duplicated, as in "`hull-ref-1+`, `hull-ref-1+` recommended". Operators install product releases (`v1.0.0`, `v1.1.0`), not reference tags.
- The OpenSpec kit asks for "a hull-core reference release after `hull-ref-12`" instead of the product release that added schema 3 recipes, Hull `v1.1.0`.

## What Changes

- Raise the pinned PSScriptAnalyzer to 1.25.0, the version the `powershell` toolchain ships, in `tools/powershell.sh`, its fallback image, `.github/workflows/ci.yml` and `toolchain-kit/.github/workflows/ci.yml`. Update the tests that assert the pin.
- Require the reference analyzer pin to equal the analyzer version of the `powershell` toolchain kit, and check it when the sibling kit checkout is present. This keeps the next kit upgrade from breaking the session check again.
- Rewrite the "Standalone Toolchain Repositories" section of `docs/templates/toolchains.md.tmpl` and re-render `docs/toolchains.md`:
  - remove the nonexistent Ubuntu row;
  - drop the repository count and the analyzer version, so they cannot drift again;
  - point to each kit's GitHub Releases for verified archives.
- In the ten kits:
  - list all six wrappers in the README, adding `hull-opal`;
  - replace `hull-ref-N` compatibility notes with product releases: no qualifier where every public Hull release qualifies, and Hull `v1.1.0` or later for the OpenSpec kit's schema 3 recipe;
  - remove the "`hull-ref-1+`" note from the Go kit's `build.sh` and `build.ps1` output;
  - update the kit tests that assert the old text.
- Distribute the updated kit CI workflow as a new `kit-ref-3` tag and adopt it in the ten kits.

## Capabilities

### New Capabilities

### Modified Capabilities

- `shared-launcher`: a new requirement, "Analyzer pin follows the powershell toolchain kit", sits next to "PowerShell files pass PSScriptAnalyzer and logic tests". It requires one analyzer version across the reference check, its fallback and the shared CI workflows, equal to the version the `powershell` toolchain kit ships. A test enforces it whenever the kit checkout is available.

## Impact

- **hull-core:** `tools/powershell.sh`, `tests/test_powershell_tool.py`, `.github/workflows/ci.yml`, `toolchain-kit/.github/workflows/ci.yml`, `docs/templates/toolchains.md.tmpl`, `docs/toolchains.md`, `docs/validation.md`, and a new `kit-ref-3` tag.
- **Ten kits:**
  - `README.md` in every kit;
  - the copied `.github/` and `tests/test_reference_copy.py`;
  - the README-asserting tests in al2023, docgen, go, node, rocky9 and rust;
  - `build.sh` and `build.ps1` in go.
- **Six wrappers:** they receive the re-rendered `docs/toolchains.md` and the new CI pin when they adopt the next `hull-ref-N`. That adoption follows the usual procedure after this change closes; it is not part of this change.
- **Releases:** none in this change. The corrected docs and pins reach users with the next Hull product release and with each kit's next release. The published `v1.1.0` and kit `v1.0.x` archives keep the old text.
