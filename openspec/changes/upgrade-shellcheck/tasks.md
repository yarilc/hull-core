# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the local ShellCheck image under the family admission policy and record the result in `docs/validation.md`. Compare GitHub publication and Docker Hub push times and verify the amd64 digest against the v0.12.0 index. Review the extra warning-level checks. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Update the image reference in `tools/shellcheck.sh`. Address findings introduced by the upgrade while preserving script behavior. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [x] 2.2 Run `bash tools/shellcheck.sh <checkout>` for each of the 17 checkouts with the candidate image and `bash -n` on scripts changed for new findings. Record checkout-level results. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Record any runtime smoke checks deferred to the next reference or kit release.
