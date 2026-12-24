# Proposal

## Why

Since `hull-ref-13`, the launcher keeps each mirror or provider session's
traffic log under the network runtime directory, in
`<runtime>/netlog/<project key>/` (`setup/netlog.py` `project_dir()`; the
`egress-traffic-log` requirement "Bounded per-project log retention"). The same
commit (`f3c1055`, 2026-12-08) gave `hull-core`'s
`tests/test_network_runtime.py` a `sessions()` helper that skips `netlog`
when a case asserts that no session directory leaked.

Each wrapper owns its own `tests/test_network_runtime.py`, so the adoptions
did not carry the helper. Five wrappers still assert
`self.assertFalse(list(self.runtime.iterdir()))` after provider sessions, at
11 call sites. A provider session keeps its traffic log in `netlog/` at
shutdown, so these cases fail even when the cleanup is correct. `hull-quartz`
hit the failure in `test_cli_credentials_and_optional_controls_both_state_modes`
during `fix-quartz-fd-warning` (record "Change: `fix-quartz-fd-warning`
(2026-12-24)"). The last full `--network` passes recorded in the five wrappers
date from 2026-11-16 or earlier, before `hull-ref-13`. The next full
`--network` host run would therefore fail in all five.

## What Changes

- **Wrapper tests.** In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`
  and `hull-slate`, `tests/test_network_runtime.py` gains `hull-core`'s
  `sessions()` helper, unchanged. The 11 cleanup assertions use
  `self.sessions()` in place of `self.runtime.iterdir()`. A leaked session
  directory still fails each case.
- **`hull-opal`.** Unchanged: its `tests/test_network_runtime.py` creates
  `self.runtime` but never lists it.
- **Records.** Each of the five wrappers adds a dated record to its
  `docs/validation.md`. The `hull-quartz` record of `fix-quartz-fd-warning`
  points its cleanup follow-up to this change. `hull-core` `docs/validation.md`
  adds a summary record.
- **No reference tag and no product change.** `tests/test_network_runtime.py`
  is a wrapper's own file, outside the shared inventory. No shared file, image,
  launcher path or `CHANGELOG.md` changes. No requirement changes, so the change
  declares `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `egress-traffic-log` already requires the launcher to keep traffic logs
in private per-project host state after the session ends. `network-egress`
("Session-owned egress resource lifecycle") already requires cleanup of the
resources a session owns. The wrapper tests now check both requirements
together, as `hull-core`'s tests already do.

## Impact

- **Code:** `tests/test_network_runtime.py` in five wrappers. No shared file
  changes, and `hull-core` code is not touched.
- **Documentation:** `docs/validation.md` in `hull-core` and in the five
  wrappers.
- **Verification:** in the session, checks that need no engine: compilation
  with the host Python and with Python 3.9, a synthetic check of the helper on
  each wrapper, a source check of every call site, and the wrappers' host unit
  modules. The provider cases need three containers and images the session
  lacks. They stay pending for the full `--network` host runs of the next
  product release.
- **Out of scope:**
  - moving `sessions()` or these cases into a shared test (they would need a
    reference tag);
  - assertions on the contents of `netlog/`, which `tests/test_netlog.py` and
    `tests/test_launcher.py` already cover;
  - any change to where the launcher keeps traffic logs.
