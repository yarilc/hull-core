# Design

## Context

See `proposal.md` for motivation. Relevant current state:

- **Two-file host store:** `setup/acl.py` stores read ACLs in
  `<store>/<key>.json` (`{schema: 1, project, acls}`) and tunnel grants in
  `<store>/tunnel/<key>.json` (`{schema: 1, project, tunnels}`), as decided
  in `add-acl-tunnel-grants` D1 so sibling wrappers at earlier `hull-ref`
  tags keep working against the shared store.
- **Per-list vs combined validation:** in `network/mirror_policy.py`,
  `acl_list()` checks `len(values) > MAX_ACLS` (64) and `tunnel_list()`
  checks `len(values) > MAX_ACLS` (64), while `acl_snapshot()` adds
  `len(acls) + len(tunnels) > MAX_ACLS`. In `setup/acl.py`,
  `check_capacity()` rejects `len(acls) + len(tunnels) >= MAX_ACLS` for both
  `add` and `add --tunnel`.
- **Snapshot pipeline:** `setup/acl.py snapshot` emits
  `{"schema":1,"acls":[...],"tunnels":[...]}` without checking the combined
  limit; `network/control.py`, `network/session.py`, and `network/proxy.py`
  all validate the snapshot through `mirror_policy.decode(..., MAX_ACL_SNAPSHOT)`
  followed by `mirror_policy.acl_snapshot()`. `MAX_ACL_SNAPSHOT` is 262,144
  bytes (256 KiB).
- **Mixed-version interaction:** an older wrapper only knows
  `<store>/<key>.json` and enforces `<= 64` entries there. It cannot know
  about `tunnel/<key>.json`, so adding read ACLs through an older wrapper
  can push `len(acls) + len(tunnels)` above 64 and cause `acl_snapshot()`
  to fail on newer wrappers.

## Goals / Non-Goals

**Goals:**
- Align the project entry-count invariant with the two-file store layout so
  no wrapper at an earlier `hull-ref` tag can produce a store state that a
  newer wrapper's `acl_snapshot()` refuses.
- Keep read ACLs and tunnel grants strictly bounded per project and within
  existing snapshot and store byte limits.
- Keep cross-kind ID uniqueness so `--hull-acl remove <id>` remains
  unambiguous across both kinds.

**Non-Goals:**
- No change to the on-disk directory layout (`<key>.json` and
  `tunnel/<key>.json`), file schema (`schema: 1`), or snapshot JSON shape.
- No change to `MAX_ACL_SNAPSHOT`, `MAX_FILE`, `acl=<sha>` readiness
  identity, qualification protocol, or proxy TLS/CONNECT enforcement.
- No backfill or changes to older `hull-ref` releases.

## Decisions

### D1. Separate 64-entry limits per kind (`MAX_ACLS = 64`, `MAX_TUNNELS = 64`)
- `network/mirror_policy.py` defines `MAX_TUNNELS = 64` beside `MAX_ACLS = 64`.
  `acl_list()` enforces `len(values) <= MAX_ACLS` (raising `PolicyError`
  naming `at most 64 read ACLs`) and `tunnel_list()` enforces
  `len(values) <= MAX_TUNNELS` (raising `PolicyError` naming `at most 64
  tunnel grants`).
- `acl_snapshot()` removes `if len(acls) + len(tunnels) > MAX_ACLS:`. It
  continues to validate `acls` with `acl_list()`, `tunnels` with
  `tunnel_list()`, and cross-kind ID uniqueness
  `{entry['id'] for entry in acls} & {entry['id'] for entry in tunnels}`.
- `setup/acl.py` checks duplicate IDs across both `acls` and `tunnels`
  (preserving unambiguous `remove <id>`), and checks capacity per kind:
  `len(acls) >= mirror_policy.MAX_ACLS` in `add()` (raising `SetupError`
  naming `at most 64 read ACLs`) and `len(tunnels) >= mirror_policy.MAX_TUNNELS`
  in `add_tunnel()` (raising `SetupError` naming `at most 64 tunnel grants`).
- `count` and `banner` continue reporting the total number of stored/active
  project ACLs across both kinds (`len(acls) + len(tunnels)`, now up to 128).
- **Why:** each file enforces its own 64-entry cap, matching the invariant
  an older wrapper already upholds for `<store>/<key>.json`. Mixed-version
  stores can never exceed either per-kind bound.
- **Alternative: keep combined 64 cap on writes, tolerate 64+64 at launch.**
  Rejected: it leaves an asymmetric rule where the proxy already admits 64+64
  entries while `add` refuses entries once the sum reaches 64.
- **Alternative: enforce combined 64 cap everywhere and fail early in
  `setup/acl.py snapshot` with recovery guidance.** Rejected: staggered
  wrapper use would still break mirror and provider launches until the
  operator manually deletes entries.

### D2. Keep `MAX_ACL_SNAPSHOT` and `MAX_FILE` at 256 KiB
- A worst-case read ACL (`MAX_RULE = 1024` characters, normalized rule plus
  single route) serializes to ~2.15 KiB of compact JSON (the GitHub preset
  is smaller at ~0.7 KiB), so 64 worst-case read ACLs occupy ~138 KiB.
- A worst-case tunnel grant (`MAX_TUNNEL_HOST = 254` characters) serializes
  to ~285 bytes, so 64 worst-case tunnel grants occupy ~18.2 KiB.
- The worst-case combined launch snapshot (64 read ACLs + 64 tunnel grants)
  is ~156 KiB, leaving ~100 KiB of headroom below `MAX_ACL_SNAPSHOT = 262144`.
- Store files remain separate (`<key>.json` and `tunnel/<key>.json`), each
  far below `MAX_FILE = 262144`. No size cap increases.

### D3. Documentation and unreleased changelog updates
- Update `docs/templates/mirrors.md.tmpl` and re-render `docs/mirrors.md`
  with `python3 -I tools/render_docs.py`.
- Update `docs/network-contract.md` (both the read ACLs paragraph and the
  `Tunnel grants` subsection).
- Update the `## [Unreleased]` `Tunnel grants` entry in `CHANGELOG.md`,
  because `add-acl-tunnel-grants` has not shipped in a product release yet.

## Risks / Trade-offs

- **Proxy holds up to 128 entries instead of 64 (64 read ACLs + 64 tunnel
  grants).** → Read ACL route matching stays capped at 64 rules (unchanged
  from before `add-acl-tunnel-grants`); tunnel grants add at most 64 entries
  to the `Proxy.rules` dictionary (O(1) lookup); total snapshot bytes stay
  below the existing 256 KiB cap.
- **Existing tests asserting combined-64 refusal need updating.** →
  `tests/test_acl.py` explicitly replaces the combined-64 assertions with
  per-kind limit tests, mixed-version 64+64 snapshot acceptance, and a
  worst-case 64+64 snapshot size check against `MAX_ACL_SNAPSHOT`.

## Migration Plan

- **Store and launches:** strictly relaxes launch snapshot validation for
  existing `schema: 1` files; no store migration is needed. Any project that
  already accumulated >64 combined entries across wrappers launches cleanly.
- **Qualification:** `network/mirror_policy.py` and `setup/acl.py` are in
  `SHARED_CODE`, so installed wrappers requalify once on upgrade, as with
  any reference release.
- **Propagation:** once applied, validated, and merged to `main` in
  `hull-core`, this change ships under the next `hull-ref-*` tag together
  with `add-acl-tunnel-grants` and `always-start-session-engine`, and
  propagates to the six wrappers via `tools/propagate.py`.
