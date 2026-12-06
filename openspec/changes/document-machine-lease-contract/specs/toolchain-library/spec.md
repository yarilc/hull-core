## ADDED Requirements

### Requirement: Local images on machine hosts are documented
Documentation SHALL state that on macOS and Windows `--hull-toolchain add` looks up a local image in the rootless engine of the dedicated Podman machine, so the image must be built or loaded in that machine, not on the host or in another machine such as `podman-machine-default`. It SHALL state that a kit building such an image starts and stops the machine under the machine lease.

#### Scenario: Kit author reads where to build a local image
- **WHEN** an operator or a kit author reads `docs/toolchains.md`
- **THEN** it states that on macOS and Windows a local image must exist in the dedicated machine's rootless engine before `add`
- **AND** it links the machine lease sections of `docs/macos.md` and `docs/windows.md` for kits that build the image

#### Scenario: Missing local image on a machine host
- **WHEN** an operator on macOS or Windows reads the documentation after `add` reported that the host engine has no local image
- **THEN** it explains that the host engine there is the dedicated machine's engine, and that an image built in another machine must be built again in the dedicated one
