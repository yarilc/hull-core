# Design

## Context

- `.github/scripts/package_release.py` builds the payload from the static `MANIFEST` in `setup/common.py`, plus the Windows entry, the metadata files and the user guides. It writes both formats and checks their members and documentation links. It never extracts or runs anything.
- `ci.yml` (dry-run) and `release.yml` then run `sha256sum -c`. `.github/` is a shared directory of `tools/propagate.py`, so the packager and both workflows reach the wrappers with each `hull-ref-N`.
- `toolchain-kit/.github/scripts/package_kit.py` already implements the kits' `release-smoke.json` with `--check-smoke` and `--report-smoke`. It is distributed by `kit-ref-N` to other repositories, so the product packager cannot import it.
- From a checkout or an extracted archive, `bash ./<name>.sh --hull-version` prints `<name> <VERSION>` and `--hull-help` prints `help/main.txt`. Both work with `env -i`, an absent `HOME` and no Podman (checked on hull-core 1.1.0, and on the six extracted `v1.1.0` wrapper archives in the workspace).
- `gh` is not installed in the working session, which also has no registry access.

## Goals / Non-Goals

**Goals:**
- One self-check implementation used by CI, the release workflow, the operator and the post-publication tool.
- Fail before publication on the defect class already seen: a file that the code needs but the payload leaves out.
- The product smoke record behaves like the kits' record, so operators learn one procedure.

**Non-Goals:**
- Running setup, a session or any container in CI. Those are covered by the operator smoke.
- Running the Windows (`.ps1`) or macOS entry from the extracted archive in CI. The operator smoke covers them on the host it runs on.
- A shared module between `package_kit.py` and `package_release.py`.
- Releasing anything or adopting the new shared files in the wrappers.

## Decisions

**D1. The self-check is a separate packager mode, `--verify-archives <dir>`, not part of `--output-dir`.**
- Packaging unit tests use synthetic fixture repositories that cannot start a launcher.
- The post-publication tool needs the same check on downloaded assets.

The workflows call both modes in sequence. Alternative rejected: a separate script under `.github/scripts/`, which would be one more shared file to propagate and keep aligned for the same logic.

**D2. Extraction walks the members itself.**
- It accepts only regular files and directories under the single `<name>-vX.Y.Z/` prefix, and refuses links, devices, absolute paths and `..` before writing anything.
- File modes come from the tar header and from the ZIP `external_attr`.
- It does not use `tarfile.extractall` or `ZipFile.extractall`: their safety filters depend on the Python patch release, and ZIP extraction drops modes.

Both formats extract into a new temporary directory created inside the asset directory, not under `/tmp`. Session and runner temporary directories may be `noexec`. The directory is removed afterwards.

**D3. The extracted product runs with a minimal, fixed environment.**
- The environment holds only `PATH`, `LC_ALL=C` and `HOME` set to a new empty directory, with no `HULL_*` variable.
- Each command has a 60-second timeout and its output is captured.
- Checks, in order: manifest paths from the extracted `setup/common.py --manifest`; `--hull-version` against the extracted `VERSION` and profile name; `--hull-help` against the extracted `help/main.txt`.

The operator's configuration can then neither influence the result nor be read.

**D4. The import rule is a static scan of the payload's Python files.**
- Every `import` and `from … import` statement is collected, including those inside functions and `try` blocks.
- A top-level name counts as local when the checkout has a `<name>.py` outside `tests/`, `tools/` and `.github/`. It comes from `git ls-files` when Git is available, else from a walk of the checkout that skips `__pycache__`.
- A local name with no file in the payload fails packaging.

Spike, in the working session on 2026-12-13: a throwaway scanner ran over the current payloads of hull-core and the six wrapper checkouts. It found 21 local modules and no finding in any of the seven repositories. Alternative rejected: a textual path scan like the kits' build-script check. The launcher scripts name many repository-only paths in comments and messages, which would make it noisy.

**D5. The smoke record copies the kits' schema and rules, with fixed required checks.**
- The fields are those of the kits' record: `version`, and `runs` entries with `arch`, `commit`, `date`, `operator`, `host` and `tests`.
- The validity rules are the kits' rules. `--check-smoke <tag>` and `--report-smoke` behave as in `package_kit.py`.
- The required checks are a constant in the packager, `setup`, `version` and `session`, instead of a per-repository `release.json`, because every product shares the same launcher and setup.

The check function is adapted from `package_kit.py` rather than imported, because the two packagers are distributed by different reference tags (D1 alternative). `release-smoke.json` is not in `MANIFEST`, so the payload already leaves it out. It is per repository, like `VERSION`, and never part of the reference copy.

**D6. Operator smoke procedure.** It goes in `docs/propagation.md`, under "Publication checks on GitHub":
1. At candidate commit C, run `package_release.py --output-dir <dir>`, then `--verify-archives <dir>`.
2. Extract the `.tar.gz` archive, or the `.zip` archive on Windows, into a new directory.
3. From that directory, run guided setup with the offline defaults: `bash ./<name>.sh --hull-setup`, or `.\<name>.ps1 --hull-setup` on Windows. This is `setup`.
4. Run the managed command with `--hull-version`. This is `version`.
5. From an empty scratch workspace, run `<command> --hull-shell -c true`. This is `session`.
6. Record the run for the host's architecture. `x86_64` is native Linux, WSL or Windows; `aarch64` is Apple Silicon macOS.
7. Commit only `release-smoke.json` on top of C, merge into `main`, wait for `verify` on that exact commit, then tag it.

**D7. `tools/verify-published-release.py` is Python and drives `gh`.**

Usage: `tools/verify-published-release.py [--owner O] [--kit] [--dest DIR] TAG REPO...`.

The `gh` commands it runs:
- `gh release view` for the release URL and asset names;
- `gh api` for the tag ref, following an annotated tag to its commit;
- `gh release download` into a new, empty directory per repository;
- `gh attestation verify <archive> --repo O/R --signer-workflow O/R/.github/workflows/release.yml`.

Behavior:
- **Checksums:** verified in Python before the attestation step.
- **Product self-check:** for a product, it loads this checkout's packager and runs D1 on the download directory, only after the checksums and both attestations pass.
- **Kit mode:** `--kit` runs the D2 member and format comparison without running anything.
- **Owner:** the default comes from this checkout's `origin` remote, and `--owner` overrides it.
- **Missing `gh`:** the tool fails, because attestations are part of the requirement.
- **Downloads:** they stay under `--dest` as evidence. The default is a new `release-verify-<tag>-<time>` directory in the current directory.

Alternative rejected: keeping and moving the Bash script. It made attestations optional, it cannot run the self-check, and it has no tests.

**D8. Test selection.**
- A new area covers `tools/verify-published-release.py` and `tests/test_verify_published_release.py`, with the Python 3.9 compile lint rule.
- A new area covers `release-smoke.json` with one check: `package_release.py --report-smoke`.
- `.github/` stays in `github-releases`.

The map's `sha256` changes, and the validation record keeps the new value.

## Risks / Trade-offs

- **[Each product release needs two real hosts]** → The operator chose this gate. One host per architecture can smoke-test every product in one sitting, and a run records any host of the right architecture.
- **[The smoke replaces the operator's installation of that product]** → Setup keeps the last working release for rollback (`docs/setup.md`). The procedure says so, and suggests a separate user account when the current installation must stay untouched.
- **[CI checks only the Linux Bash entry]** → The manifest check covers the presence of the Windows and macOS files. Running those entries is part of the operator smoke on a Windows or macOS host. The record names the host, so a release smoke-tested only on Linux and macOS is visible.
- **[A local module name that shadows a standard library module is treated as local]** → The spike found none. The error names both files, and the fix is to include or rename the module.
- **[The tool runs downloaded code]** → It runs only after the checksum and the provenance attestation for the expected repository and workflow pass, with the D3 environment, from a new directory.
- **[`gh` and GitHub are unavailable in the working session]** → The tool is tested with a fake `gh`. A real run against the published `v1.1.0` releases is follow-up after closure.
- **[Tags published before this change have no smoke record]** → The rule applies to the workflow at the pushed tag. Existing releases are not re-published.

## Migration Plan

1. Land the change in hull-core.
2. hull-core's next product tag needs its own `release-smoke.json`.
3. The wrappers adopt the shared `.github/` files with the next `hull-ref-N`, in a separate change. Until then, their release workflow is unchanged.
4. Remove the workspace root's `fetch-hull-releases.sh`, and keep the extracted `hull-releases/` data.

Rollback: revert the hull-core commit. No wrapper or release changes until adoption.
