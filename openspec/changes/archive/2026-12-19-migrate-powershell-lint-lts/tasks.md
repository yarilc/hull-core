# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the local PowerShell lint image under the family admission policy and record the result in `docs/validation.md`. Resolve a vendor-published stable LTS image and confirm its supported architectures. If an official digest for the existing route is unavailable, use the maintained 7.6 LTS archive and compatible base packaging pattern already exercised by `powershell-toolchain`. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Update `tools/powershell.Containerfile` and only the helper setup necessary for the new base. Keep PSScriptAnalyzer pinned to 1.25.0 and verify its offline installation. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [x] 2.2 Run `test_powershell_tool` and the session-supported `tools/powershell.sh` lint and shim suites. Record the base digest, detected version, module version and any deferred host checks. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Run the PowerShell lint fallback build on a native linux/amd64 host.
- Run the Windows PowerShell 5.1 validation on a Windows host after closure.
