# Design

## Context

`launcher/macos/machine.py` centralizes host-side Podman Machine commands in `run_podman()`. It captures stdout and stderr but inherits stdin. On the reported macOS `libkrun` host, the startup subprocess waited for the default-connection prompt while the launcher held the lifecycle lock. The Windows setup, install and launch paths use `Enter-MachineSession`, which calls `Start-PodmanMachine` and captures the output of `podman.exe` through `Invoke-PodmanProbe`. The Windows symptom was reported by the operator. On both platforms, questionnaires and guest input travel through separate entry and transport code.

## Goals / Non-Goals

**Goals**

- Isolate host machine management from the caller's input while retaining bounded calls and captured diagnostics.
- Leave the terminal available for the setup questionnaire and the guest session.

## Decisions

1. Pass `stdin=subprocess.DEVNULL` to `subprocess.run()` in `run_podman()`. All calls through this helper already capture output and implement their user-facing decisions in the wrapper. Podman documents that a non-terminal stdin skips the connection-selection prompt when no connection-update flag is supplied. This applies to every automatic start through the helper, including setup and ordinary launch. [Podman startup documentation](https://docs.podman.io/en/stable/markdown/podman-machine-start.1.html)
2. In Windows `Invoke-PodmanProbe`, start `podman.exe` with `ProcessStartInfo`, redirect stdin and close the input stream immediately. Use the existing pattern in `tools/windows-validate.ps1` for starting a process and reading stdout and stderr concurrently. Preserve validated arguments, environment filtering, normalized diagnostics and exit codes. Keep the process API compatible with Windows PowerShell 5.1 and PowerShell 7.
3. Keep the change at each host machine subprocess boundary. Setup questions still use the host terminal, and the SSH and WSL transport continue to forward terminal or redirected input to the guest. Keep the existing macOS timeout handling.
4. Exercise each startup helper with a simulated stopped machine and a different default connection. Fake Podman should detect whether stdin is noninteractive. Cover Windows setup, advanced setup, installation and ordinary launch, plus the existing redirected input and exit status cases.

## Risks / Trade-offs

- If a host-side Podman command fails with closed stdin, the launcher continues to report its captured error or timeout. Setup interactions are provided by the wrapper itself.
- The synthetic regressions verify subprocess wiring. Confirm the startup case on Apple Silicon and Windows with the host's Podman Machine.

## Migration Plan

Install the updated host launchers through the normal macOS setup and Windows install flows. The updated commands can start the existing VM using its current connection settings.
