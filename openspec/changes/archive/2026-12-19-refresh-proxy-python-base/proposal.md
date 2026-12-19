# Proposal

## Why

The current proxy base is older than the admitted same-tag build. Its Python line is supported, and the newer image includes Debian package updates.

## What Changes

- Move the CONNECT proxy Python base from `python:3.11-slim-bookworm` digest `94a8fee35252` to digest `ef56ae98435c` on the same line, or a later admitted digest carrying the Debian fixes, subject to the update admission policy.
- Change the base digest in `network/Containerfile` and record the package and image diff. The wrapper copies follow normal reference propagation.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. The proxy is built and identified by the protected setup. Changing its image changes the restricted qualification identity.
- After the reference release is adopted, verify wrapper setup and restricted qualification on the operator hosts.
