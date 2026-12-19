# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the Rocky Linux 9 runtime-test fixture under the family admission policy and record the result in `docs/validation.md`. Check the current tag index and platform digests, then review RLSA and package differences for the fixture. The December 13 index observed in Explore was `64a737ce96c4`. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Refresh the test-only sources in `tests/systemd-sample.Containerfile`, `tests/mirror_rpm_runtime.py`, and `tests/fixtures/mirror-molecule/molecule/default/targets.yml` and align the expected fixture references. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [x] 2.2 Run `test_image_pins`, the credential-free RPM mirror integration, and the nested systemd sample in supported sessions. Record any temporary sample override and observed architecture. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Repeat Rocky nested systemd and RPM mirror verification on host architectures deferred by the session.
