# Design

## Context

See [proposal.md](proposal.md) for scope. Between `hull-ref-13` and `hull-ref-14`, the shared CI workflow added `fetch-depth: 0`. Its wrapper fallback already ran `test_wrapper` before `test_setup_wrapper` under `set -e`. The adoption checklist ran a smaller set of modules. This accounts for both the late discovery of the failures and the absence of the Slate setup assertion from the hosted log.

The failing runs are recorded in `logs_131121627654-hull-opal.zip` and `logs_131121677834-hull-slate.zip` under `verify/7_Host unit tests.txt`. The Slate failures were also reproduced locally, including the setup suite's single stale assertion. The local ARM64 sandbox rejects `AF_UNIX` socket creation, so the Opal architecture check was verified independently and the probe collision was reproduced with a simulated socket.

## Goals / Non-Goals

**Goals**

- Preserve the coverage of exact launcher arguments, setup help dispatch, and provider command and policy behavior.
- Run the provider fixtures with the native architecture and a fresh socket path on each probe.

**Non-Goals**

- Changes to the shared launcher, restricted platform validation, workflow, provider policy, or release pins.
- Authenticated provider calls, image rebuilds, and new CI runners.

## Decisions

### Keep Slate's assertions tied to the adopted contract

Require `notmpcopyup` in the exact `/hull-home` tmpfs argument and retain the independent `/tmp` assertion. `notmpcopyup` keeps the ephemeral home free of image content and is already specified in `container-isolation`. Update the setup dispatch test to require `Session options:` while preserving its exit-status and no-side-effect checks. Checking just for a mount or generic help text would leave these tests unable to catch a regression in the behavior they cover.

### Derive Opal's fixture architecture from the test host

Set `FAKE_PLATFORM.arch` from `os.uname().machine`, following the existing Slate restricted fixture. The real validator compares that value with the native architecture before provider arguments are constructed. A fixed `x86_64` value would pass admission on the current hosted runner and fail on ARM64. Preserve the existing account policy, credential and YOLO assertions.

### Probe socket support within each relevant YOLO test

Run the probe after test setup and bind through `/proc/self/fd` in a unique temporary directory inside the fixture's test storage. Clean up the directory after closing the socket and its directory descriptor. Keep the existing skip behavior for the two YOLO cases when socket creation or binding is unavailable. Leave the account and policy assertions active. A probe evaluated from both decorators writes the same `probe.sock` during discovery. Closing the first socket leaves its pathname, so the second bind reports a failure even on a capable host.

## Risks / Trade-offs

- Local Unix socket restrictions can prevent a complete Opal run. Record the observed restriction and use a socket-capable x64 host for conclusive evidence.
- Hosted CI stops at its first failing module. Run both Slate modules directly before relying on a hosted rerun, and inspect the full `verify` job for each candidate commit.

## Migration Plan

Apply the test fixes independently in the two wrapper repositories on their adopted `hull-ref-14` baseline. Run the focused suites and reference copy checks, then verify both candidate commits in the normal GitHub workflow once authorized publication makes them available. Record results in each wrapper's validation record. Each repository's test patch can be reverted independently if it introduces a verification regression.
