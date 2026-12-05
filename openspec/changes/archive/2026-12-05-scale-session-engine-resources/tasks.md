# Tasks

## 1. Sandbox defaults

- [x] 1.1 Set the Bash and Python defaults to 4 CPUs, 6 GiB, and 1024 tasks. Update the launcher help, `docs/setup.md`, `docs/security.md`, and `docs/launcher-contract.md`. Verify that the existing launcher, setup, and qualification tests agree on the new defaults, legacy preference migration, and explicit saved and exported overrides.

## 2. Private engine limits

- [x] 2.1 Derive the three engine budgets from the normalized sandbox values when an engine is needed. Apply the specified minima and print the warning fields for each adjustment. Extend the existing launcher budget cases to cover defaults, 8 CPUs with 12 GiB and 2048 tasks, fractional CPU input, each minimum below and at its threshold, and the absence of engine warnings for a session without an engine.
- [x] 2.2 Pass and verify separate expectations for the engine and agent. Use the derived engine limit for both the cgroup task limit and the startup rlimit fallback. Verify delegated, partially delegated, `cgroupfs`, and unavailable-fallback cases and confirm that mismatched engine limits prevent agent startup. Run the existing launcher suite and measure the effective engine cgroup or rlimit in the relevant runtime check when available.
- [x] 2.3 Update `docs/toolchains.md` with the formulas, minima, warning, and enforcement rules. Check that the default and override examples match the launcher tests and that readers can identify which limits apply to all nested test containers.

## 3. macOS machine setup

- [x] 3.1 Share the CPU and memory questions between basic and advanced setup. Use inspected values for existing machines and saved or first-run defaults for creation. Verify new machine sizing, an existing machine whose live settings differ from saved settings, and continuation with unchanged sizing in `tests/test_macos_launcher.py`.
- [x] 3.2 Implement the sizing mismatch exit under the lifecycle lock. Verify that both setup modes give manual stop, removal, and rerun guidance for the selected machine, explain guest data loss, and exit before altering machine state, settings, or guest setup. Cover a simultaneous disk or volume change and confirmation of the existing sizing. Update the macOS Quick Start and `docs/macos.md` to match both paths.

## 4. Windows machine setup

- [x] 4.1 Show guest-visible online CPUs and total memory separately from the sandbox limits in both Windows setup modes. Verify both modes through the existing Windows shim and setup tests, including independently unavailable readings and a read-only WSL settings path.
- [x] 4.2 Present the global WSL 2 configuration guidance in setup and document it in `docs/windows.md`. Verify that both modes identify `processors` and `memory`, the scope across all WSL 2 distributions, and the effects of `wsl --shutdown`.

## 5. Integration acceptance

- [x] 5.1 Run the applicable shared launcher and setup regressions and `git diff --check`. On available target hosts, verify that new setup values reach the agent and the private engine on the next launch, and that macOS and WSL 2 display the machine values independently. Record platform evidence and any unavailable checks in `docs/validation.md`.

## Follow-up after closure

- On a real Apple Silicon host, run the macOS setup checklist with a disposable Podman Machine and confirm manual replacement guidance before changing any VM.
- On a Windows host, verify resource reporting in both WSL setup modes and run `tools/windows-validate.ps1` with Windows PowerShell 5.1.
- On a prepared Linux or WSL host, run the release-selected runtime checks and measure the private engine's delegated cgroup limits and PID fallback.
