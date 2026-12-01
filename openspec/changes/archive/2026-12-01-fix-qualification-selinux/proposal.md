# Proposal

## Why

On Apple Silicon, `sandbox-ref-40` successfully compiled the native guard. Offline setup then failed because SELinux denied the qualification peer access to `qualification_peer.py`, which was bind-mounted from the managed release with its original label.

## What Changes

- Make the complete offline qualification gate usable with rootless Podman and SELinux in enforcing mode. Cover the peer, positive controls and guarded probes in both qualification state layouts.
- Scope container-accessible labels to disposable files and directories owned by the gate or launch. Preserve the permissions and labels of the managed release, real workspace and persistent state.
- Report a bounded diagnostic when the peer exits before readiness. Keep the existing required evidence and fail closed on missing controls.
- Record the result of the Windows/WSL working-session checks separately from the Apple Silicon smoke test after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `network-egress` covers the offline qualification gate with SELinux enforcing, including fixture handling and peer startup failure.

## Impact

The fixed qualification gate, the shared launcher and restricted-session mount preparation, qualification tests and the validation record are affected. The offline gate continues through the production guard and launcher. Mirror and provider qualification remain covered by regression checks for the shared code.
