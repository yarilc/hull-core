# Tasks

## 1. Make macOS machine management noninteractive

- [x] 1.1 Set `stdin=subprocess.DEVNULL` in the host-side `run_podman()` helper. Add a regression through the stopped-machine startup path with a different default Podman connection that verifies the Podman subprocess gets noninteractive stdin. Exercise the existing macOS lifecycle and terminal-transfer tests to verify setup and guest input still work.

## 2. Make Windows machine management noninteractive

- [x] 2.1 Redirect and close stdin for host `podman.exe` in `Invoke-PodmanProbe`. Preserve its arguments, env filtering, captured output and exit code. Extend the Windows shim tests to verify noninteractive Podman stdin when starting a stopped machine through `--container-setup`, `--container-advanced-setup`, `--container-install` and ordinary launch. Check existing WSL terminal and redirected-input behavior.

## 3. Verify and record

- [x] 3.1 Run the applicable checks from `python3 -I tools/select-tests.py`, the macOS launcher suite, the Windows shim suite when available, strict OpenSpec validation and `git diff --check`. Run independent checks in parallel and use fast, economical models for independent delegated validation where available. Record results and environment limits in `docs/validation.md`.

## Follow-up after closure

- On Apple Silicon with `libkrun`, verify the updated managed launcher can start a stopped `sandboxes` machine from a terminal while another stopped machine's connection is the default. Confirm the guest shell opens without a connection-selection prompt, the default connection stays selected, and the last session stops the dedicated machine.
- On Windows, repeat a cold start with another stopped machine's connection set as the default. Exercise setup, installation and ordinary launch, and check that the guest still receives terminal or redirected input in both supported PowerShell editions.
