# Proposal

## Why

On the Apple Silicon Podman Machine with SELinux `Enforcing`, `sandbox-ref-43` passed local qualification. The setup smoke session then exited with status 139. The guest journal showed `container_t` denied `map` on `/opt/sandbox-egress/guard`, which was bind-mounted from the release in a home labeled `default_t`.

A later spike in the guest showed:

- the policy itself expects `default_t` for the guest home;
- confined containers can open, read and execute files there, but cannot map them or write there;
- a staged copy mounted `ro,Z` runs;
- the Mac shared volume (`virtiofs`, `context=nfs_t`) is writable from a container without relabeling.

Ordinary sessions therefore crash on the installed guard. If the guard ran, the wrapper's state directories and toolchain library in the guest home would still be unusable.

## What Changes

- **Release files in sessions.** Every restricted session mounts staged, verified copies of the installed guard and the other release files it binds, with a private container label, as offline qualification already does. The release keeps its labels.
- **Setup labels wrapper-owned directories.** On engines with SELinux enabled, guided setup lists in its plan and, with the operator's consent, gives the shared container label to:
  - the wrapper's state directories;
  - the toolchain library;
  - its own disposable smoke workspace.

  Setup reports each persistent label change as a preparation effect.
- **Launches label only what they create.** A launch may give the container label only to copies and directories it creates itself, such as a new isolated state directory. A pre-existing wrapper-owned directory without a container-accessible label stops the launch before container creation, with guidance to rerun setup or label that directory.
- **Workspaces are never relabeled.** As before, a denial on the operator's workspace is reported by the engine.
- **Documentation.** The README, setup, launcher and toolchain documentation and `AGENTS.md` describe this split.
- **Validation.** Record the working-session checks for closure as `sandbox-ref-44`, and the Apple Silicon setup and session as follow-up after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-isolation`: the standard runtime policy keeps rejecting automatic relabeling of host binds, and its denial scenario now separates workspace denials from the state check. A new requirement covers staged release inputs, labels limited to launch-created copies and directories, and the check on wrapper-owned directories under SELinux.
- `container-setup`: a new requirement covers consented labeling of wrapper-owned directories by setup on SELinux hosts.
- `toolchain-library`: the security-module documentation requirement states how the library is labeled on SELinux hosts.

## Impact

Affected areas:

- **Launcher and session helper:** the state checks and directory creation in `launcher/core.sh`; release-file staging in `network/session.py`.
- **Setup:** the plan, labeling and smoke workspace in `setup/setup.py`; library creation reporting in `setup/toolchains.py`.
- **Tests and documentation:** their tests and docs.

Unchanged: the guard, the qualification gate, the images and the operator workspace contract.

Mirror and provider sessions get the same staged release files. Their full acceptance under enforcing SELinux and the session container engine on such hosts remain separate validation. All of these files are shared, so the sibling wrappers adopt the change through `tools/propagate.py`. Their agent state directories get the same setup labeling through the profile.
