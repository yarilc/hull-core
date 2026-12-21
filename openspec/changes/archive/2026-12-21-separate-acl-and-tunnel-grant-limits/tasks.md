# Tasks

## 1. Separate snapshot and store capacity limits

- [x] 1.1 Update `network/mirror_policy.py` to define `MAX_TUNNELS = 64` beside `MAX_ACLS = 64`, update `acl_list()` and `tunnel_list()` messages to name `read ACLs` and `tunnel grants` respectively, and remove the combined `len(acls) + len(tunnels) > MAX_ACLS` rejection in `acl_snapshot()` while keeping per-list validation and cross-kind duplicate ID rejection; verify by updating `TunnelRuleTests` in `tests/test_acl.py` (64 read ACLs + 64 tunnel grants accepted, 65 of either kind rejected, worst-case 64+64 snapshot stays within `MAX_ACL_SNAPSHOT`, cross-kind duplicate ID rejected) and running `python3 -B tools/parallel_tests.py test_acl test_mirror_profiles`.
- [x] 1.2 Update `setup/acl.py` so `add()` enforces `len(acls) < mirror_policy.MAX_ACLS` (naming `read ACLs`) and `add_tunnel()` enforces `len(tunnels) < mirror_policy.MAX_TUNNELS` (naming `tunnel grants`) while keeping cross-kind duplicate ID refusal; verify by updating `StoreTests` in `tests/test_acl.py` (64 read ACLs blocks a 65th read ACL while admitting tunnel grants up to 64, 64 tunnel grants blocks a 65th tunnel grant while admitting read ACLs up to 64, and `snapshot`/`count` accept a mixed-version store with 64 read ACLs plus tunnel grants) and running `python3 -B tools/parallel_tests.py test_acl`.

## 2. Documentation and release notes

- [x] 2.1 Update `docs/templates/mirrors.md.tmpl` and re-render `docs/mirrors.md` with `python3 -I tools/render_docs.py`, update `docs/network-contract.md` (read ACLs and `Tunnel grants` sections), and update the `## [Unreleased]` `Tunnel grants` entry in `CHANGELOG.md` to state the independent 64-read-ACL and 64-tunnel-grant limits; verify with `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py`, and `python3 -B tools/parallel_tests.py test_render_docs test_alignment`.

## 3. Working-session validation and records

- [x] 3.1 Run the full selection printed by `python3 -I tools/select-tests.py` (unit tests, Python 3.9 compile of changed Python files, lint and checks, `openspec validate separate-acl-and-tunnel-grant-limits --strict`, and `python3 -I .github/scripts/privacy.py check`), record results and unavailable checks in `docs/validation.md`, and remove the resolved >64 defect note from `openspec/workspace-history/memory/open-items.md`.

## Follow-up after closure

- Archive `separate-acl-and-tunnel-grant-limits` on the user's request, syncing the `project-egress-acl` delta into `openspec/specs/project-egress-acl/spec.md`.
- Include this change in the next `hull-ref-*` tag together with `add-acl-tunnel-grants` and `always-start-session-engine`, and propagate the shared files to the six wrappers with `tools/propagate.py`.
- Cover the runner modes (`--qualification`, `--network` and the remaining modes) on WSL and the native Linux host at the next product release.
