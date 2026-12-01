# Spec Delta

## MODIFIED Requirements

### Requirement: Fixed engine hardening exceptions
The engine container SHALL run as an unprivileged user after its startup step. Over the standard policy it SHALL relax only what nested containers and image operations need:
- the user-namespace helper capabilities;
- the chroot capability, for layer extraction and builds;
- the FUSE and TUN devices;
- an unmasked procfs;
- disabled SELinux labelling, including explicit `label = false` in the engine image's `containers.conf`;
- `sethostname` and `setdomainname` over the host's default seccomp profile;
- the startup step that delegates its cgroup subtree.

The wrapper SHALL NOT widen these for a nested tool.

#### Scenario: Engine container inspected
- **WHEN** an engine container is inspected
- **THEN** its configured user, capabilities, devices, masks, labels and seccomp profile match exactly the documented exceptions, and its running processes run as the engine user with the ownership-change capability only in their bounding set

#### Scenario: Engine container configuration disables nested SELinux labeling
- **WHEN** the session engine image's `containers.conf` is inspected
- **THEN** it sets `label = false` under `[containers]` alongside `log_driver = "k8s-file"`, while keeping rootless private namespace defaults

#### Scenario: Image operations in a session
- **WHEN** a session builds an image with a `RUN` step, or loads an image whose layers its engine does not have
- **THEN** the operation succeeds within these exceptions

#### Scenario: Tool needs more
- **WHEN** a nested tool fails because it needs a privilege outside these exceptions
- **THEN** the wrapper adds nothing, and the limitation is recorded in the validation record
