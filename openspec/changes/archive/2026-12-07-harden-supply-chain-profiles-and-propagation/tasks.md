# Tasks

## 1. Profile caps and `native.forwarded_env` (`hull-core`)

- [x] 1.1 Update `network/agent_profile.py` to raise `native.protected_env` cap to 64, `auth` methods cap to 16, and `auth.<method>.hosts` cap to 128, and add optional `native.forwarded_env` (exact names and `PREFIX_` prefixes, rejecting neutral/reserved names). Add unit tests in `tests/test_agent_profile.py` and verify with `python3 -B -m unittest tests.test_agent_profile`.
- [x] 1.2 Update `launcher/macos/entry.py` and `launcher/windows/core.ps1` to forward host variables matching `native.forwarded_env` while strictly enforcing the unified blocklist. Add unit tests in `tests/test_macos_launcher.py` and `tests/windows/shim_tests.ps1` and verify `tests.test_macos_launcher` passes.

## 2. `Containerfile` alignment and supply-chain hardening (`hull-core`)

- [x] 2.1 Update `Containerfile` in `hull-core` to align the base image digest (`sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`) and `OPENSPEC_VERSION=2.3.0` with the wrappers, wire `NODE_EXTRA_CA_CERTS` from `/run/secrets/build-ca` to `npm install`, and pass `--ignore-scripts` for `@fission-ai/openspec`.

## 3. `tools/propagate.py` rollback and mode-only propagation

- [x] 3.1 Update `tools/propagate.py` so `plan()` detects mode-only changes (`new_files[p] != old_files[p]`) and `apply()` rolls back modified/added files and deletes the temporary `adopt-<new>` branch on failure. Add unit tests in `tests/test_propagate.py` and verify with `python3 -B -m unittest tests.test_propagate`.

## 4. Verification and validation record

- [x] 4.1 Run `tools/select-tests.py`, unit tests (`test_agent_profile`, `test_macos_launcher`, `test_propagate`, `test_alignment`, `test_legacy_names`), static checks (`bash -n`, `legacy-names.py`, `render_docs.py --check`, `git diff --check`, `openspec validate --strict`), and Python 3.9 compilation via parallel Gemini Hydrogen subagents; record results in `docs/validation.md`.
