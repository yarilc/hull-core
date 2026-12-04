# Proposal

## Why

When a launcher starts a stopped Podman Machine from a terminal, Podman can ask whether to change the default connection. The macOS launcher captured this prompt while waiting for input, and the same symptom was reported on Windows during setup or installation.

## What Changes

- Run host-side Podman Machine commands on macOS and Windows with noninteractive stdin so starting the dedicated machine can proceed with the user's existing default connection.
- Cover setup, including advanced setup, and ordinary launch on both platforms, plus Windows `--container-install`. Verify that the question prompts and guest sessions still receive caller input.

## Capabilities

### New Capabilities

### Modified Capabilities

- `macos-launcher` — Automatic machine startup works from a terminal without a Podman connection-selection prompt.
- `windows-launcher` — The host Podman Machine helper runs noninteractively during setup, installation and ordinary launch.

## Impact

The affected helpers are `launcher/macos/machine.py` and `launcher/windows/machine.ps1`. The macOS launcher suite and Windows PowerShell shim tests cover the subprocess and terminal behavior.
