# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the shared Hull runtime Node.js line under the family admission policy and record the result in `docs/validation.md`. Compare the Node 22 to 24 migration and security notes, check the exact Bookworm index and installed package versions, and verify Node engine constraints for the six CLI pins. Check separately for Debian glibc fixes. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Move all seven root `Containerfile` `FROM` lines and current image-pin expectations together, and update the shared runtime specification and current maintenance guidance, including the Node line named in the durable spec's Purpose when the delta is applied. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1. Compare the resulting code and records with the delta spec scenarios. When applying the delta, align the durable spec's Purpose with the Node.js 24 baseline.
- [x] 2.2 Run each `test_image_pins.py`, family alignment and image smoke suite. Verify `node --version`, CLI or reference shell startup, HTTPS bootstrap and installed toolchain checks in the available session environments. Include stale-image refusal and renewed qualification. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Validate builds, setup, rollback and supported wrapper launch modes on x86_64 and aarch64 after closure, as part of the next release.
