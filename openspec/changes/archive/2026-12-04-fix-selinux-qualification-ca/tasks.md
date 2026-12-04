# Tasks

## 1. Stage and verify the qualification CA bundle

- [x] 1.1 Stage the selected CA bundle in a labeled private directory for the SELinux identity probe. Extend the qualification tests to verify the mounted copy, its digest, the disabled path and cleanup after a label or probe failure.
- [x] 1.2 Run the selected qualification and related checks in the working session, record the results and unavailable prerequisites, and run strict OpenSpec validation and `git diff --check`.

## Follow-up after closure

- The macOS operator smoke of the updated reference wrapper passed with host CA import enabled.
- Adopt the new reference tag in Antigravity and rerun `--container-setup` with host CA import on the enforcing Apple Silicon Podman Machine. Verify a cold managed launch and repeat the standard CA smoke.
