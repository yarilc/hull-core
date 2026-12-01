# Tasks

## 1. Guard packaging

- [x] 1.1 Update `network/build-guard.sh` to stage the exact three compiler inputs and a distinct output directory under private native scratch storage. Verify with a focused compiler stub that only the scratch directories are mounted, with `ro,Z` and `rw,Z`, and that the immutable image, UID/GID mapping, read-only root and disabled networking remain in effect.
- [x] 1.2 Publish the guard and digest through the existing output path and extend the owned compiler cleanup to remove the scratch tree. Verify that success leaves a valid digest and no scratch files, and exercise a compiler failure or interruption with the existing setup-owned container ID cleanup test. Check the manual packaging guidance in `network/README.md` against the script's interface.

## 2. macOS workspace guidance

- [x] 2.1 Update the macOS section of `README.md` with a `podman machine init --volume` example, same absolute paths and read/write guest access for the intended workspace shares. Verify the note also specifies that the Mac directories used as share roots deny group write and explains the launcher checks on machine control paths.

## 3. Working session validation

- [x] 3.1 Run shell syntax checks and the setup unit suite. Run the existing guard packaging equivalence and offline setup runtime checks if the prepared images and rootless service are available. Record results and environment limits in `docs/validation.md`.

## Follow-up after closure

- On the Apple Silicon Podman Machine with SELinux enforcing and the external workspace mapped, rerun fresh offline `--container-setup`. Verify that the native static guard builds and qualifies, setup activates the candidate, and a normal session starts from a shared project.
