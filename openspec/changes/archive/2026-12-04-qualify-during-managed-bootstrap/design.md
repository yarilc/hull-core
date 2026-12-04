# Design

## Context

The macOS guest consumer verifies the request, workspace and installed release, then runs `setup/launch.py`. The Windows entry starts its Podman Machine, runs the installed WSL bootstrap and namespace entry, and reaches the same managed launcher through the installed command. A Linux managed command also invokes `setup/launch.py`. Both desktop launchers hold a session lease and stop their dedicated machine after the last lease ends. On Windows the WSL kernel may remain running if another distribution uses it, so the guest-observed boot ID determines report validity.

The shared launcher resolves the effective settings and calls the qualification check before starting the application. Setup already runs the full gate before activating a candidate. The report fingerprint includes the engine-visible Linux boot ID. A successful standalone qualification can therefore become stale as soon as the last invocation stops the machine.

## Goals

- Start an ordinary managed restricted session in one command, including after a guest reboot.
- Use the existing credential-free fixtures, enforcement checks and protected reports.
- Preserve the original invocation's I/O and fail closed before any application code when startup cannot qualify.

## Decisions

1. **Use the shared managed launch path.** After validating the installed release and effective mounts, the managed launcher selects the bootstrap policy for ordinary restricted sessions. The common launcher passes this internal selection to its existing qualification check after it resolves effective arguments. Host and workspace inputs cannot select the managed bootstrap policy. Help, setup, explicit qualification and host management retain their own paths. Direct manual launches continue to require matching evidence.

2. **Use the existing identity and gate, then check the result.** Qualify the effective mode, image IDs, profile, policy, trust settings, hardening, engine and current boot through the fixed gate. When a matching reusable report exists, use the normal check. When evidence for the effective identity is missing, display a short progress message on stderr, run the gate with detached application input, verify identity stability and publish through the existing atomic writer. Keep the existing behavior for policy identities that cannot be reused. Unsafe paths or an invalid current report remain errors. No image maintenance, setup prompts or provider requests are part of automatic qualification.

3. **Coordinate bootstrap within the guest.** Use a bounded lock scoped to the protected release and qualification identity. Recheck for a reusable report after acquiring it. Hold and release the lock within the existing bounded qualification subprocess, with cancellation and owned-resource cleanup. Let the host session lease cover the entire call. Different identities retain their own reports. This avoids duplicate reusable gates during concurrent cold starts without changing machine shutdown.

## Risks and verification

- The first restricted launch after a reboot can take longer. A diagnostic on stderr explains the work, while stdout and stdin stay available to the regular command.
- Changes to code or the execution environment can make the report stale. The gate must produce new evidence for that exact identity and fail before the application on a prerequisite error, timeout or failed check.
- Use the installed-release workflow to deploy the shared launcher changes. Each updated release still passes candidate setup qualification before activation.
- The reported macOS cold-start failure and standalone qualification success are operator observations. The Windows path and its last-session stop were verified by reading the PowerShell entry, WSL bootstrap, and managed launcher. Real Windows and macOS cold-start tests remain platform follow-up.
