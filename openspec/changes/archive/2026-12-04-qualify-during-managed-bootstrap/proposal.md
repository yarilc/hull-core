# Qualify restricted installations during managed bootstrap

## Why

Guided setup qualifies the current guest boot, and the managed launcher can then stop the dedicated Podman Machine. The next boot produces a different fingerprint, so an otherwise working installation can ask for manual qualification every time it starts.

The failure was observed after fresh macOS setup in mirror mode. Code inspection confirms that the Windows launcher also stops its machine after the last session and uses the same boot-bound qualification check in the guest.

## What Changes

- Integrate the existing fixed qualification gate into ordinary restricted launches from a protected managed installation on macOS, Windows, and Linux. A missing matching report triggers the gate once before application execution. Reuse matching evidence when eligible.
- Keep qualification bound to effective launch inputs and the current Linux boot. If the gate fails, abort startup with its diagnostic.
- Keep `--container-qualify` available for diagnostics and manually prepared installations.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-launcher` — Obtain current qualification during managed restricted startup when needed.
- `container-setup` — Qualify the effective settings of a managed launch, including explicit budget overrides.
- `macos-launcher` — Qualify a fresh guest boot within the session's machine lease.
- `windows-launcher` — Use the same qualification path inside the protected WSL bootstrap.
- `network-egress` — Require new evidence when the profile or its policy changes and state how managed startup obtains it.

## Impact

The managed entry, shared launcher and qualification helper need to carry the bootstrap policy into the existing checked launch path. Setup still qualifies its candidate before activation. Existing installed releases acquire the new behavior when updated through setup.
