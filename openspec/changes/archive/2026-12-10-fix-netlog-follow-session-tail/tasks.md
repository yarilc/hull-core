# Tasks

## 1. Follow through session shutdown

- [x] 1.1 Add a deterministic regression in `tests/test_netlog.py` that lets the follower read an initial record and an incomplete line, then completes the line, appends a final record and runs retention between polls. Confirm the test reproduces the missing tail on the current reader.
- [x] 1.2 In `setup/netlog.py`, keep a validated open log and its read state until the follower drains it and exits. Clear the active marker after the retention attempt, including empty and failed attempts. Verify that readable and JSON output emit each complete record once and in order before the shutdown message. Cover marker cleanup and descriptor closure on normal exit and interruption.
- [x] 1.3 If the follower never opened the live log, open the exact retained token of the selected session in the same project using the existing file checks. Verify that a newer retained session cannot replace the selected one, that an empty session finishes successfully and that snapshots and `--session` keep their selection behavior. Run `python3 -B -m unittest tests.test_netlog`.

## 2. Integration validation

- [x] 2.1 Run the checks selected by `python3 -I tools/select-tests.py` and strict OpenSpec validation. Verify launcher dispatch and preservation of the session exit status on retention failure. Record the selector report, checkout hash, results and any unavailable checks in `docs/validation.md`.

## Follow-up after closure

- Run the selected runner modes in full on native Linux and WSL for the next reference release. Recheck the launcher and setup cases that the working session cannot exercise.
- Carry the fix through the next shared reference adoption and verify the six wrappers using the adoption checklist.
