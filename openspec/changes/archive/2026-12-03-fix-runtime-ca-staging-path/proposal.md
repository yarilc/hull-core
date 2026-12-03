# Proposal

## Why

`test_ca_mount_and_environment` in `tests/test_runtime.py` fails in the runtime runner on every commit since `sandbox-ref-48`:

```
Error: statfs /tmp/tmp.…/ca-bundle.pem: no such file or directory
```

Since `support-selinux-toolchains-and-ca`, the launcher stages a private `0400` copy of the host CA bundle in its session directory. In unrestricted mode it creates that directory with `mktemp -d`, under `TMPDIR`.

`tests/run-runtime.sh` runs the suites in a runner container, whose `/tmp` is private, and the engine it drives cannot see that path. Only identical paths on the runner's native volume reach the engine. `RuntimeTests` sets no `TMPDIR`, so the staged bundle lands where the engine cannot mount it. `SessionEngineTests` in the same file already sets `TMPDIR` to its native volume for the same reason, for the session's `hosts` file.

No host has run the default runtime mode since `sandbox-ref-48`, so the failure was first seen in the `sandbox-ref-54` session (`8ffba97` and `c712cd3`). On a real host the launcher and the engine share `/tmp`, so the product is not affected.

## What Changes

- **The runtime test environment.** `RuntimeTests` in `tests/test_runtime.py` sets `TMPDIR` to its native volume, as `SessionEngineTests` does, so the launcher's session directory and staged files exist at the same path for the engine.
- **The wrappers' first adoption.** `docs/propagation.md` step 2 gains the same item for wrappers whose own `tests/test_runtime.py` has unrestricted sessions with staged files, which today is Claude's `test_ca_mount_and_environment`.
- **Record.** `docs/validation.md` records this change and resolves the `sandbox-ref-54` finding.

Not in this change:
- The launcher's staging location. On a host the launcher and the engine share `/tmp`, and the session directory belongs in `TMPDIR`.
- The `--setup-runtime` CA prompt that answers with a runner-only path (`/etc/ssl/certs/ca-certificates.crt` on Rocky 9), recorded earlier as a separate host issue.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The product's behavior does not change; the change corrects the runtime test environment only (`skip_specs: true`).

## Impact

**Changed:**
- `tests/test_runtime.py`: one environment entry in `RuntimeTests.setUp`;
- `docs/propagation.md` and `docs/validation.md`.

**Unchanged:**
- No shared file changes, so no tag is needed. `tests/test_runtime.py` is a per-wrapper file.
- The wrappers apply the same fix in their own adoption, following `docs/propagation.md`.
