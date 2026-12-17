## ADDED Requirements

### Requirement: Restore reports local images lost with the machine
Before `--hull-toolchain restore` installs a saved recipe, it SHALL check that every local image the recipe lists exists, by its image ID, in the dedicated machine's rootless engine. A missing one SHALL fail that recipe before anything is fetched, naming the image and saying that a machine recreation loses local images: build the image again in the machine, for example with the kit that built it, and add the recipe that build writes. Independent saved recipes SHALL still be restored.

#### Scenario: Local image lost with the machine
- **GIVEN** the saved recipes of `db`, which lists a local image, and `solo`, which lists none, and a recreated machine whose engine lacks that image
- **WHEN** the operator runs `--hull-toolchain restore`
- **THEN** `db` fails naming its image ID and the rebuild step before any store or fetch operation, `solo` is restored, and the command exits nonzero

#### Scenario: Local image still present
- **WHEN** the machine's engine still has the saved recipe's local image under the recorded ID
- **THEN** `restore` installs the toolchain as before

## MODIFIED Requirements

### Requirement: Local images on machine hosts are documented
Documentation SHALL state that on macOS and Windows `--hull-toolchain add` looks up a local image in the dedicated Podman machine's rootless engine, so the image is built or loaded there, not on the host or in another machine. It SHALL state that a kit building such an image runs under the machine lease, and that recreating the machine loses local images, so their toolchains are built and added again instead of restored.

#### Scenario: Kit author reads where to build a local image
- **WHEN** an operator or a kit author reads `docs/toolchains.md`
- **THEN** it states that on macOS and Windows a local image must exist in the dedicated machine's rootless engine before `add`
- **AND** it links the machine lease sections of `docs/macos.md` and `docs/windows.md` for kits that build the image

#### Scenario: Missing local image on a machine host
- **WHEN** an operator on macOS or Windows reads the documentation after `add` reported that the host engine has no local image
- **THEN** it explains that the host engine there is the dedicated machine's engine, and that an image built in another machine must be built again in the dedicated one

#### Scenario: Machine recreated
- **WHEN** an operator reads the restore and local-image sections of `docs/toolchains.md` before recreating the machine
- **THEN** they state that `restore` cannot bring back a toolchain with a local image, and that its kit, or another build of the image, builds it in the new machine and writes the recipe to add
