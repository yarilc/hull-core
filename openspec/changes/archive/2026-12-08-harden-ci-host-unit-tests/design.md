# Design

## Context

See `proposal.md` for the CI failures (`logs_129674284033.zip`) and the `hull-cobalt` `AF_UNIX` workaround (`86104cd`).

Three constraints govern the solution:
- `network/qualify.py` is part of `SHARED_CODE` in `network/qualification_records.py` and is propagated unchanged to all five sibling wrappers; changes must remain strictly agent-neutral and preserve the existing qualification protocol and security guarantees.
- `tests/test_launcher.py`, `tests/test_session.py`, `tests/test_qualification.py`, `tests/test_setup.py`, and `tests/test_guard.py` are shared tests listed in `tests/test_alignment.py` (`SHARED_TESTS`); they must stay agent-neutral and compatible with Python 3.9+ standard library only.
- On Linux, `AF_UNIX` `sockaddr_un.sun_path` is limited to 108 bytes (107 non-NUL bytes). Opening the parent directory with `os.open(dir_path, os.O_RDONLY | os.O_DIRECTORY)` and binding `/proc/self/fd/<fd>/<filename>` keeps the bind path under ~30 bytes regardless of `HULL_TEST_TMPDIR` or test prefix length. This pattern is already used in `network/qualify.py`, `tests/test_qualification.py`, `tests/test_guard.py`, and `tests/mux_fault_boundary.py`.

## Goals / Non-Goals

**Goals:**
- Guarantee that `late.sock` in `network/qualify.py` (and `tests/test_guard.py`) never exists at its final path before `listen()` has completed.
- Eliminate `/proc/<pid>/stat` TOCTOU `FileNotFoundError` crashes across all four process-termination checks in `tests/test_session.py` and `tests/test_qualification.py`.
- Eliminate `AF_UNIX` path-length failures in shared host test fixtures (`tests/test_launcher.py`, `tests/test_session.py`, `tests/test_setup.py`) for any `HULL_TEST_TMPDIR` depth, and keep `tests/test_wrapper.py` prefix concise.
- Add deterministic unit tests that verify each fix directly without relying on timing luck.

**Non-Goals:**
- Changing CI runner paths (`HULL_TEST_TMPDIR`), worker counts, or `.github/workflows/ci.yml`.
- Editing sibling wrapper repositories directly (shared changes flow from `hull-core` via `tools/propagate.py` after tagging).
- Altering qualification report schemas, check lists, or enforcement semantics.

## Decisions

### 1. Atomic bind-listen-rename for `late.sock`
In `network/qualify.py`'s `endpoints()` (`late()` thread):
1. Create the `AF_UNIX` `SOCK_STREAM` socket and register it in `sockets` immediately so the `finally` block always closes it.
2. Bind it to `/proc/self/fd/{directory}/.late.sock.tmp`.
3. Call `server.listen(8)`.
4. Publish it atomically via `os.rename('.late.sock.tmp', 'late.sock', src_dir_fd=directory, dst_dir_fd=directory)`.
5. On `OSError` during bind/listen/rename, unlink `.late.sock.tmp` (ignoring `FileNotFoundError`) and re-raise.

Apply the same temp-name → `listen(4)` → `os.rename()` sequence in `tests/test_guard.py`'s `create_late()`.

**Why over joining the `late` thread before `peer.connect()` alone:** Joining only solves the host-side `peer.connect()` in `qualify.py`, while the in-container probe (`network/qualification_probe.py`) or `FakePhase.guarded()` still polls `late.sock` on disk. Atomic `bind` → `listen` → `rename` guarantees that *every* observer (host, container, or in-process test fake) sees `late.sock` only after it is already listening. On Linux, renaming an `AF_UNIX` socket dentry preserves its bound inode and listening `struct sock` (the same property `hardlink.sock` and `alias.sock` already rely on).

### 2. TOCTOU-safe `/proc/<pid>/stat` process-exit helper
Define a small helper (inline or module-level in `tests/test_session.py` and `tests/test_qualification.py`):
```python
def process_gone_or_zombie(pid):
    try:
        stat = Path(f'/proc/{pid}/stat').read_text()
    except (FileNotFoundError, ProcessLookupError):
        return True
    _, _, tail = stat.rpartition(')')
    fields = tail.split()
    return bool(fields) and fields[0] == 'Z'
```
Use it in all four sites:
- `tests/test_session.py:671` (`test_interrupted_start_group_is_terminated_and_stop_recovers_ownership`)
- `tests/test_session.py:725` (`test_stop_respects_the_remaining_deadline`)
- `tests/test_qualification.py:1285` (`test_bounded_subprocess_group_cleanup`)
- `tests/test_qualification.py:1563` (`test_ordinary_report_check_interruption_preserves_shutdown_budget`)

**Why over catching `FileNotFoundError` inline with `.split()[2]`:** Parsing after `rpartition(')')` avoids misparsing if a process's `comm` field ever contains spaces or parentheses, and centralizing the read eliminates repeated `exists()` + `read_text()` TOCTOU races.

### 3. Directory-FD `AF_UNIX` binding in shared test fixtures
Replace direct full-path `socket.bind(str(...))` calls in shared fixtures with directory-descriptor binding (`/proc/self/fd/<fd>/<socket_name>`):
- `tests/test_launcher.py` (`synthetic_install`'s embedded `network/control.py` fixture): open `p / 'transport'` with `os.O_RDONLY | os.O_DIRECTORY` and bind `/proc/self/fd/{fd}/proxy.sock`.
- `tests/test_session.py` (`FAKE_CONTROL` embedded `network/control.py` fixture): same pattern on `session / 'transport'`.
- `tests/test_setup.py` (`test_socket_validation_rejects_rootful_and_cr_responses`): open `temporary.name` with `os.O_RDONLY | os.O_DIRECTORY` and bind `/proc/self/fd/{fd}/podman.sock`.

Additionally, shorten `hull-core/tests/test_wrapper.py`'s temporary directory prefix from `'hull-wrapper-'` to `'core-'` to match the concise convention introduced in `hull-cobalt` (`'cobalt-'`, commit `86104cd`).

**Why over only shortening prefixes in each wrapper's `test_wrapper.py`:** Shortening prefixes is fragile—any deeper `HULL_TEST_TMPDIR` or workspace path can still cross 108 bytes. Binding through `/proc/self/fd/<fd>/...` removes the length dependency altogether across `hull-core` and all five wrappers once propagated, while keeping `test_wrapper.py` tidy.

## Risks / Trade-offs

- **Qualified code identity changes (`network/qualify.py`)** → Expected and safe: `network/qualify.py` is in `SHARED_CODE`, so existing installations simply re-qualify once updated. Sibling wrappers will adopt the change cleanly via the standard `hull-ref-*` propagation flow.
- **Hidden `.late.sock.tmp` briefly present before rename** → No probe or test enumerates directory entries in `project`; both `qualification_probe.py` and `test_qualification.py` inspect explicit socket names only, and error cleanup removes `.late.sock.tmp` on failure.
- **Linux `/proc/self/fd` assumption** → All affected code and tests already target Linux (`AF_UNIX` + `/proc/self/fd` is already used throughout `network/qualify.py`, `tests/test_qualification.py`, `tests/test_guard.py`, and `tests/mux_fault_boundary.py`).
