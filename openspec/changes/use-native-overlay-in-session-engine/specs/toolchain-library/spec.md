## ADDED Requirements

### Requirement: Old-format image store is refused
A store whose `overlay/.has-mount-program` marker reads `true` is an old-format store: an earlier Hull's store helper wrote it for fuse-overlayfs. `--hull-toolchain add` and `restore` of a recipe that lists images, and `verify` of a toolchain that lists images, SHALL refuse an old-format store before they fetch, store or check anything, and SHALL leave the library unchanged. Their message SHALL name the store and give the platform's rebuild guidance, the same as setup's. Toolchains without images SHALL be added, restored and verified as before, since they never use the store. `remove` SHALL keep working on an old-format store, deleting the images no other toolchain lists. A store without the marker, or with any other content, SHALL NOT be refused.

#### Scenario: Add on an old-format store
- **GIVEN** the library's store marker reads `true`
- **WHEN** the operator runs `--hull-toolchain add` with a recipe that lists an image
- **THEN** the command fails with the rebuild guidance before fetching, and the library, its index and the store are unchanged

#### Scenario: File toolchain beside an old-format store
- **GIVEN** the library's store marker reads `true`
- **WHEN** the operator adds or verifies a toolchain that lists no image
- **THEN** the command proceeds as before and leaves the store unchanged

#### Scenario: Restore on an old-format store
- **GIVEN** the library's store marker reads `true`, and a saved recipe that lists an image is missing from the library
- **WHEN** the operator runs `--hull-toolchain restore`
- **THEN** that recipe fails with the rebuild guidance before it is fetched, independent saved recipes are still restored, and the command exits nonzero

#### Scenario: Verify on an old-format store
- **WHEN** the operator runs `--hull-toolchain verify` for a toolchain that lists an image, on a library whose store marker reads `true`
- **THEN** the command fails with the rebuild guidance and starts no check engine

#### Scenario: Remove from an old-format store
- **WHEN** the operator removes an image toolchain from a library whose store marker reads `true` and no session engine runs
- **THEN** the toolchain and the images no other toolchain lists are deleted, the index is regenerated, and the marker still reads `true`

#### Scenario: New store
- **WHEN** the library has no store yet, or its store marker reads `false`
- **THEN** the commands proceed as before

## MODIFIED Requirements

### Requirement: Read-only image store in the library
The library SHALL keep recipe images in one image store inside it, written only by `--hull-toolchain`. The command SHALL write the store through a helper container of the installed engine image, using the host's network and the host CA trust saved by setup. The helper SHALL get no FUSE device and SHALL write layers in the kernel overlay format that session engines read. The store SHALL keep each image's registry digests. An image shared by several toolchains SHALL be stored once and kept until no toolchain lists it.

#### Scenario: Digests kept
- **WHEN** `add` pulls an image by the digest of a multi-platform index
- **THEN** both the index digest and the platform digest resolve to that image in a session engine

#### Scenario: Shared image
- **WHEN** two toolchains list the same image and one of them is removed
- **THEN** the image stays in the store until the other toolchain is removed too

#### Scenario: Helper container scope
- **WHEN** `add` writes the store
- **THEN** its helper container mounts only the store and, when host CA trust is enabled, the CA bundle, and no workspace, state or installation path

#### Scenario: Store in the kernel overlay format
- **WHEN** `add` stores an image whose layers delete or replace files of lower layers
- **THEN** the store's layers hold no `.wh.` whiteout files, its marker reads `false`, and a session engine lists the same files in a container of that image as the host engine does
