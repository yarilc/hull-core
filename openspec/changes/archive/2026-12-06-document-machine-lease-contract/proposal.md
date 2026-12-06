# Proposal

## Why

On macOS and Windows, `--hull-toolchain add` looks for a local image in the rootless engine of the dedicated `hull` machine. The wrappers keep that machine running only while a session holds a lease, so it is stopped whenever no session is open. A toolchain kit that builds a local image therefore has to start `hull`, build in it and stop it again, without stopping it under an open session and without being stopped mid-build.

The kits cannot do that today, because the lease layout the wrappers share is internal. `docs/launcher-contract.md` describes it as an implementation detail of the shared launcher. Neither the operator guides nor any requirement present it as an interface that other programs may join, so it could change without notice. On 2026-12-06 the al2023 kit built its image in `podman-machine-default` on Windows. Registration then failed with "The host engine has no local image", and nothing in the documentation explains that the "host engine" is the engine inside the `hull` machine.

## What Changes

- **Lease contract:** the machine lease becomes a documented contract that host tools may join on macOS and Windows. The contract states:
  - the lock directory and the lifecycle and session lock files;
  - the locking primitive on each platform;
  - the order of the start and stop steps;
  - that a held session lock counts as a live user, whichever program holds it;
  - the cleanup of stale locks;
  - that another running machine is refused and that `podman machine` commands run with standard input closed.
- **Unchanged behavior:** the wrappers already behave this way, and existing shared tests cover a lock held by a foreign process (`tests/test_macos_launcher.py`, `tests/windows/shim_tests.ps1`). The change adds requirements that fix this behavior as an interface, so a later change to the layout must be explicit.
- **Documentation:**
  - `docs/templates/macos.md.tmpl` and `docs/templates/windows.md.tmpl` gain a "Machine lease for host tools" section.
  - `docs/templates/toolchains.md.tmpl` states that on macOS and Windows a local image must be built or loaded in the dedicated machine's rootless engine, explains the "host engine" wording of the `add` error there, and points kit authors to the lease section.
  - `docs/launcher-contract.md`, which already lists both layouts, marks them as a host-tool contract whose change breaks kits.
- **No shared file changes:** `launcher/`, `network/`, `setup/` and the shared tests are untouched, so this change needs no reference tag and no propagation. The wrappers' rendered guides pick up the new sections at their next adoption.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `macos-launcher`: adds the macOS machine lease as a contract for host tools.
- `windows-launcher`: adds the Windows machine lease as a contract for host tools.
- `toolchain-library`: adds the documentation of where a local image must exist on macOS and Windows, and how a kit reaches that engine.

## Impact

- **Files:** documentation only.
  - `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl` and `docs/templates/toolchains.md.tmpl`, with their renders `docs/macos.md`, `docs/windows.md` and `docs/toolchains.md`;
  - `docs/launcher-contract.md`;
  - `docs/validation.md`.
- **Behavior:** no launcher, setup or test behavior changes.
- **Consumers:**
  - the `use-hull-machine-lease` changes in `al2023-systemd-toolchain` and `docgen-toolchain` implement this contract;
  - any future kit that builds a local image follows it as well.
- **Compatibility:** the contract describes the layout that `hull-ref-1` already ships, so kits that follow it work with every `hull-ref-1+` wrapper.
