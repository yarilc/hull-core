# Tasks

## 1. Peer startup and positive controls

- [x] 1.1 Stage the fixed peer and control client scripts and inputs in gate-owned native scratch storage. Extend `test_qualification.py` to verify the private read-only script mounts for IPv4 and dual-stack gates and the original release paths stay outside relabel requests.
- [x] 1.2 Detect early peer exit and report bounded, sanitized startup diagnostics. Verify readiness, early exit, timeout, owned cleanup and report refusal in the qualification tests.

## 2. Guarded qualification probes

- [x] 2.1 Stage the guarded probe scripts, verified guard and resolver input through the existing restricted launch lifecycle. Verify the staged guard matches the preflight digest and prove in `test_session.py` and launcher tests that only verified scratch copies receive private mount labels.
- [x] 2.2 Scope shared labels to the synthetic project and private labels to single-consumer inputs and state. Verify both qualification state layouts, the fixed Unix socket path aliases and late peer, cleanup after cancellation, and separation between concurrent gates. Verify that ordinary workspace and persistent-state binds keep the existing mount contract.

## 3. Working session validation

- [x] 3.1 Run the qualification, session, launcher, setup and alignment suites in the working session. Exercise the installed offline gate with the production runtime and guard toolchain if available. Record results and unavailable checks in `docs/validation.md`, including regression evidence for the shared mirror and provider paths.

## Follow-up after closure

- On the Apple Silicon Podman Machine, verify `getenforce` reports `Enforcing` and run fresh offline `--container-setup`. Record peer readiness, positive and guarded evidence, both state layouts, session-engine qualification where applicable, report publication, the ordinary setup smoke and release activation. Record the stage and AVC evidence for any additional failure.
- After the `sandbox-ref-41` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.
