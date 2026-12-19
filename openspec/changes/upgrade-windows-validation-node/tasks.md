# Tasks

## 1. Upstream admission

- [ ] 1.1 Recheck the Windows validation Node.js recipe under the family admission policy and record the result in `docs/validation.md`. Review the official Node.js 24 release notes and signed archive checksums. Confirm that the selected Linux x64 package is the same release used by the standalone Node kit if its pin remains current. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [ ] 2.1 Update the embedded recipe's version, Linux x64 archive URL and SHA-256 in `tools/windows-validate.ps1`, and keep registration and restore using the same version. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [ ] 2.2 Analyze `tools/windows-validate.ps1` with the pinned PSScriptAnalyzer, run relevant shim tests, and validate the generated recipe through the existing schema path in the session. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- On Windows PowerShell 5.1, run `tools/windows-validate.ps1` against an authorized disposable checkout and confirm the embedded recipe is added, launched and restored.
