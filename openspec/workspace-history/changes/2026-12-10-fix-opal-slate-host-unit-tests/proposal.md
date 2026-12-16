# Proposal

## Why

The GitHub `Host unit tests` step failed for `hull-opal` and `hull-slate` after the `hull-ref-14` rollout. Opal's provider fixture assumes ARM64 on an x64 runner, and Slate's wrapper assertions still expect output from before `hull-ref-13`.

## What Changes

- Align Slate's ephemeral home assertion with `notmpcopyup` and its setup dispatch assertion with the rendered `Session options:` heading.
- Make Opal's synthetic provider fixture match the host architecture and isolate each Unix socket readiness probe so both provider YOLO cases run on capable hosts.
- Verify the affected suites and the existing GitHub `verify` job in both wrappers, including the release packaging dry-run.

## Capabilities

### New Capabilities

### Modified Capabilities

The test corrections enforce existing launcher and CI requirements. This change uses `skip_specs: true`.

## Impact

Implementation scope is `hull-slate/tests/test_wrapper.py`, `hull-slate/tests/test_setup_wrapper.py`, `hull-opal/tests/test_wrapper.py`, and the two wrappers' validation records. The checks use the shared workflow and runtime already pinned by `hull-ref-14`.
