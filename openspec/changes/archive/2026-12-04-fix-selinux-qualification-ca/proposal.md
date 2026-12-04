# Qualify the selected CA bundle on SELinux

## Why

Antigravity setup on an enforcing macOS Podman Machine could build the candidate but failed to qualify when the operator imported host CAs. The confined identity probe received `PermissionError` on its bind mount of the guest CA bundle. The operator's retry with standard CA trust passed.

## What Changes

- Give the confined identity probe an SELinux-readable temporary copy of the selected CA bundle when host CA trust is enabled on an SELinux engine.
- Hash the selected bytes inside the probe and keep the original trust store intact. A failed stage or probe stops qualification.

## Capabilities

### New Capabilities

### Modified Capabilities

- `host-ca-trust` covers the restricted qualification probe on SELinux.

## Impact

The shared qualification code, identity digest and qualification fixture tests change. Adopters receive the fix through a new reference tag.
