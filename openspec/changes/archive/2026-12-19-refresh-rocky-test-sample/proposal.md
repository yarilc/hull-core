# Proposal

## Why

Rocky has published a newer `9-ubi-init` image. The test fixture currently names an old amd64 image in several entry points.

## What Changes

- Move the Rocky Linux 9 runtime-test fixture from amd64 `9-ubi-init` digest `99cbe0f114cc` to the admitted `9-ubi-init` platform digest `0e02ee0d2051` on amd64 and `583f3198533d` on arm64 where the fixture supports architecture selection, subject to the update admission policy.
- Refresh the test-only sources in `tests/systemd-sample.Containerfile`, `tests/mirror_rpm_runtime.py`, and `tests/fixtures/mirror-molecule/molecule/default/targets.yml` and align the expected fixture references.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. The same image family is used by a systemd sample, the RPM proxy runner and a Molecule target. The separately released Rocky kit has its own recipes and publication path.
- Repeat Rocky nested systemd and RPM mirror verification on host architectures deferred by the session.
