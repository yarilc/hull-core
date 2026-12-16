# Release record: `release-and-align-hull-wrappers`

## 1.1 Starting state (recorded 2026-12-09)

Working session: Linux `aarch64` container, Python 3.11.2, all seven checkouts clean on `main`.

| Repository | `main` HEAD | Reference pin | Verified pinned commit |
| --- | --- | --- | --- |
| `hull-core` | `8a07874c8a56de6296dabdcc166fd7cdd3764d30` | tag `hull-ref-12` (`f4e45cfe43641d01c86f2c01771b1529b7c3eee8`, annotated, peeled commit `48fa126e3ee389b7012e8659591aa3aa975ce750`) | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-amber` | `04adcec` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-cobalt` | `496e331` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-jade` | `9b62b24` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-opal` | `201a5de` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-quartz` | `1c891d1` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| `hull-slate` | `314d8cf` | `hull-ref-12` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |

Local tag occupancy in `hull-core`: `hull-ref-1` … `hull-ref-12` (no `hull-ref-13`). Wrappers hold no reference tags. The release name resolved from these refs is **`hull-ref-13`**.

Remote access limitation: SSH transport cannot run (`error: cannot run ssh: No such file or directory`); HTTPS through the session proxy fails with `CONNECT tunnel failed, response 502`. Local refs are authoritative for this rollout; no tag was replaced.

Starting-tag verification (`python3 -B -m unittest tests.test_reference_copy` in each wrapper): all six passed (5 tests each), confirming the old tag, commit, manifest hashes and byte-identical shared files.

Selector for the candidate (`python3 -I tools/select-tests.py --tag hull-ref-12` in `hull-core`): 153 changed paths since the tag, `map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`. The current `8a07874` candidate cannot be read by `tools/propagate.py::shared_set` because `tests/test_alignment.py` uses a starred comprehension in `SHARED_TESTS` (task 1.2 restores the literal form).

## 1.2 / 1.3 Reference preparation (recorded 2026-12-09)

- `tests/test_alignment.py::SHARED_TESTS` is now a literal tuple; all twelve rendered help fixture paths are enumerated. `tests/test_propagate.py::RealSharedInventory` reads the old tag (103 shared files, 41 shared tests, no help paths) and the working tree (55 shared tests, including all twelve help paths) with the same `shared_set` reader. Both `tests.test_propagate` (42 tests) and `tests.test_alignment` (30 tests) pass.
- `setup/family-paths.json` now lists `hull-opal` with `.rovodev`, `.config/acli`, `.local/share/acli` and `.agents`. The alignment test detects a present sibling whose profile names its directory but is absent from the table, ignores non-product copies such as `.release-copy`, and scopes Amber's `.config/openspec` exception to a manifest pin of `hull-ref-12`. New tests cover the unlisted sibling, a Rovo Dev path conflict from a schema 3 recipe check, and the legacy/adopted Amber cases.
- Reference documentation and the `prepare-hull-ref-13` delta specs now describe the six-wrapper family and seven-row parity table; `openspec validate prepare-hull-ref-13 --strict` passes.
- The candidate's shared inventory is 121 files: the 103 at `hull-ref-12` plus `network/hull-fetch`, `setup/acl.py`, `setup/family-paths.json`, `setup/netlog.py`, `tests/test_acl.py`, `tests/test_netlog.py` and the twelve rendered help fixture files. No shared file was removed.
- `prepare-hull-ref-13` was validated strictly, closed and archived as `2026-12-09-prepare-hull-ref-13`; main specs were synchronized. The reference release record and six-wrapper parity row were committed on `hull-core/main` at `48971b7ecd5998328dcd66708fbf36cf75eba4d7`.
- Pre-tag dry runs by commit SHA against all six clean wrappers succeeded (`exit 0`), each planning the same 31 modified, 18 added and no removed shared files, with `not adopted: none`. Manifest rewrites resolve to the candidate commit, rendered docs and help are listed, and every dry run left its target clean. Opal's `enable-opal-yolo-mode` planning dir was preserved in a temporary stash during its dry run (it is restored after adoption and was not modified).
- Workspace main specs `product-naming` and `shared-runtime-base` were reconciled with the seven-project inventory (Opal in the product list, identifier prefixes, Rovo Dev identifiers and family-wide base digest checks); all three workspace validations pass strictly.
## 2–3. Wrapper adoptions (recorded 2026-12-09)

Each wrapper was adopted with the reviewed `hull-ref-13` plan, on branch `adopt-hull-ref-13`, with local OpenSpec changes validated strictly and archived as `2026-12-09-adopt-hull-ref-13`. The `agent_help` text moved verbatim to `agent/help.txt`, bundled OpenSpec was removed from every image recipe, image tests assert its absence, docs and help were re-rendered, and `docs/validation.md` holds the checklist map digest `1eb6b04b…dbbd4`, per-command results, reference evidence and pending host follow-up. All runner modes were unavailable here because wrapper images are absent and `podman` cannot pull from `localhost`; those failures are environmental. An offline schema 3 recipe acceptance check was added to every validation record (clean recipe accepted, `.config/acli/cache` refused naming Rovo Dev, 17 reserved paths).

| Wrapper | Adoption commit | Merge into `main` | Session evidence |
| --- | --- | --- | --- |
| `hull-amber` | `c6090fa` | `5a5e19e`, plus `18d136b` docs-only | Triad 61 (60 ok, 1 skip); image pins 8/8; setup wrapper 11/11; Amber's `.config/openspec` removed from profile and launcher; two `test_wrapper` restricted-platform failures reproduce on unmodified `main`. |
| `hull-cobalt` | `fd18d03` | `cb4413c`, plus `39c6294` docs-only | Triad 61 (1 skip); image pins 10/10; Antigravity suite failures identical on unmodified `main`. |
| `hull-jade` | `7960fb0` | `9ca549e`, plus `751286a` docs-only | Triad 61 (1 skip); image pins 9/9; release packaging 3/3; setup wrapper 12/12 after a stale rendered-help expectation was corrected; wrapper restricted-platform failures reproduce on `main`. |
| `hull-opal` | `04d8a27` | `23d7a34`, plus `bbe0e61` docs-only | Triad 61 (1 skip); image pins 2/2; setup wrapper 13/13; Rovo policy 7/7; contract 14/14; 22 README links and 10 management-help entries checked; one pre-existing `AF_UNIX` wrapper error reproduces on `main`. The concurrent `enable-opal-yolo-mode` session later committed and merged its own work; the temporary stash was left untouched. |
| `hull-quartz` | `7761507` | `ab0e82c`, plus `7c68c17` docs-only | Triad 61 (60 ok, 1 skip); wrapper/profile/image suites 66 (59 pass, 5 session `AF_UNIX` failures, 1 error, 1 skip) with the remaining failures reproduced on unmodified `main`; release packaging and version checks passed. |
| `hull-slate` | `9c9b95a` | `39bc887`, plus `a7784ec` docs-only | Triad 61 (1 skip); image pins 9/9; agent profile 26 (25 ok, 1 skip); wrapper/setup-wrapper failures identical on unmodified `main`; `openspec validate --specs` 15/15. |

## 4. Family-wide alignment (recorded 2026-12-09)

- The seven-row `docs/network-contract.md` parity table is byte-identical in all seven repositories (`sha256 04a6afb041664bdb…`). The reference cell and all six adoption cells name `hull-ref-13`; every "Real enforcement" cell keeps its original tag and result.
- Each of the six manifests names `hull-ref-13` and peeled commit `48971b7ecd5998328dcd66708fbf36cf75eba4d7`, has exactly 121 entries, and every entry's SHA-256 equals the corresponding blob in the tagged shared inventory. `tests.test_reference_copy` passes in all six wrappers, so the already-rendered help fixtures remain byte-identical to the tag.
- All seven root `Containerfile` files pin `docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb`. No image recipe contains bundled OpenSpec, all six guides describe schema 3 and the `openspec-toolchain` kit, and `git diff --check` passes in all seven repositories. All seven are clean on `main` with their adoption and parity commits; the extra OpenSpec session in `hull-opal` was committed by its own session and is part of clean `main`.
- The core family alignment test passes 30/30 with all six wrappers at the new pin. `openspec validate release-and-align-hull-wrappers --strict`, `product-naming` and `shared-runtime-base` all pass.

### Resolved release

- Tag: **`hull-ref-13`** (annotated), commit **`48971b7ecd5998328dcd66708fbf36cf75eba4d7`**, peeled commit identical.
- Remaining host checks (pending, not blocking local closure): reference `tools/select-tests.py --full` modes on WSL and native Linux; `tools/adoption-run.sh ../<wrapper> hull-ref-12 hull-ref-13` for each wrapper on a supported host; manual macOS/Apple Silicon and Windows PowerShell 5.1 checks; ShellCheck with the pinned image; real-account Rovo Dev verification under separate operator authorization; pushing `main` and the tag to `origin`.

- Annotated tag **`hull-ref-13`** created on `48971b7ecd5998328dcd66708fbf36cf75eba4d7`. `git cat-file -t` reports `tag` and the peeled commit is the same SHA. Repeated dry runs with the tag succeeded for all six wrappers (`exit 0`), with the manifest pointing to `hull-ref-13` at that commit. Rendered-doc lists cover README, the six user guides and five help files for five wrappers; Opal already had rendered help, so only README is listed there. Each plan reports the `agent_help` migration, and the checklist map digest is `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`. Every target remained clean.
