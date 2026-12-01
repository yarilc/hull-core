# Tasks

## 1. Unix fixture endpoint

- [x] 1.1 Add the fixed `unix` operation to `network/qualification_peer.py`. It binds the stream, seqpacket and datagram endpoints under `/workspace`, prints a fixed readiness line, prints one fixed line per endpoint that receives the exact positive payload, ignores other payloads and refuses any other argument. Update the module docstring. Verify in `test_qualification.py` by running the operation against a private temporary root, with each socket type delivering evidence, a wrong payload producing none, and an unknown argument rejected.

## 2. Gate flow

- [x] 2.1 For each phase, stage a separate copy of the peer program. Create and start the listener with `--security-opt label=level:s0`, the project mounted `rw,z`, the staged copy `ro,Z`, no network, the existing hardening and the gate's ownership label. Wait for its readiness with the fixture's own stage name. Before creating `alias.sock` and `hardlink.sock`, check that the three bound paths are sockets owned by the caller. Keep the host-created late socket, and mount the project `rw` for the control client and the guarded launch in every mode. Verify in `test_qualification.py`:
  - the listener arguments for offline, mirror and provider;
  - separate copies for the peer and each phase listener;
  - readiness, early exit and timeout diagnostics that are bounded and sanitized;
  - no relabel option on the control client's project mount;
  - refusal of a bound path that is not a caller-owned socket.
- [x] 2.2 Replace the host server evidence with the listener's output. Require the three exact lines from a bounded tail within the existing short deadline. Remove the listener with a bounded budget at the end of each phase, including after a failure, and rely on the owned cleanup after cancellation. Verify in `test_qualification.py`:
  - missing, partial or foreign lines fail with the Unix positive control error and no report;
  - a datagram arriving after the control exits is accepted within the deadline;
  - the listener is removed after success, failure and cancellation;
  - concurrent gates keep separate projects, listeners and mounts.
- [x] 2.3 Update the offline qualification paragraph in `network/README.md` to describe the confined Unix fixture endpoint and its `s0` level. Verify the text matches the implemented mounts and labels.

## 3. Working session validation

- [x] 3.1 Run the qualification, session, launcher, wrapper, setup, setup wrapper, macOS launcher and alignment suites, `git diff --check` and strict validation of this change in the working session. Run a real Podman smoke of the shipped `unix` operation at `label=level:s0` with a client exchanging the three socket types on a disposable named volume. Record the results and the unavailable installed gate checks under `sandbox-ref-42` in `docs/validation.md`, including regression evidence for mirror and provider.

## Follow-up after closure

- On the Apple Silicon Podman Machine, verify `getenforce` reports `Enforcing` and run fresh offline `--container-setup`. Record the Unix positive controls, the guarded evidence in both state layouts, report publication, the ordinary setup smoke and release activation. Record the stage and AVC evidence for any additional failure.
- After the `sandbox-ref-42` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync `network-egress`, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-42`.
- Propagate `sandbox-ref-42` to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
