# Tasks

## 1. Qualify through the managed launcher

- [x] 1.1 Route protected managed restricted launches through the bootstrap qualification policy after normal preparation resolves the effective settings. Verify with launcher tests that the managed Mac, Windows and Linux paths reach the check, and that help, setup, explicit qualification, host management and unrestricted launch retain their intended flows.
- [x] 1.2 Use the existing fixed gate when managed startup lacks current evidence. Reuse trusted matching evidence and enforce the existing boot, policy and hardening bindings. Verify changed boot, mode and budget cases, missing evidence, matching evidence, unsupported prerequisites, unsafe current evidence and a failed gate that never executes the application.
- [x] 1.3 Coordinate concurrent qualification with bounded protected locking and preserve application input and existing cleanup behavior. Verify concurrent ordinary launches, interruption, a matching report published by another process, and terminal and piped inputs.
- [x] 1.4 Update managed setup and platform guidance with the bootstrap behavior, expected cold-start latency, release update procedure and diagnostic use of `--container-qualify`. Verify commands and diagnostics against the launcher.

## 2. Verify and record the integration

- [x] 2.1 Run applicable checks from `python3 -I tools/select-tests.py`, strict OpenSpec validation and whitespace checks. Run independent selected checks in parallel with fast economical models where available. Record results and concrete environment limits in `docs/validation.md`.

## Follow-up after closure

- On Apple Silicon with libkrun, run fresh mirror setup and launch the installed command with the dedicated machine stopped. Verify gate success, shell entry in the same invocation, and shutdown when the last wrapper exits. Repeat a cold launch and exercise piped input.
- On Windows PowerShell 5.1 and PowerShell 7, repeat against the managed WSL distribution. Verify correct behavior both with a new Linux boot ID and with a WSL kernel that stays alive.
