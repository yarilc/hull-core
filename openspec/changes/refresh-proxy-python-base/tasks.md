# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the CONNECT proxy Python base under the family admission policy and record the result in `docs/validation.md`. Recheck both platform manifests and compare their installed Debian package versions. Evaluate an image carrying glibc `2.36-9+deb12u15` through the policy's emergency path if it has appeared. The `ef56ae98435c` build still carried `deb12u14` at the recorded check. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Change the base digest in `network/Containerfile` and record the package and image diff. The wrapper copies follow normal reference propagation. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [x] 2.2 Run the selected image, proxy, TLS and qualification checks, including `test_network_policy`, `test_tls_proxy`, and `test_qualification` where selected. Exercise the real network modes available in the session and record the selected checks and proxy identity. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Recheck the emergency admission at or after 2026-12-20 23:07:22 UTC.
- After the reference release is adopted, verify wrapper setup and restricted qualification on the operator hosts.
