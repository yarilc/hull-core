# Spec Delta

## ADDED Requirements

### Requirement: Per-wrapper setup image identity
Setup SHALL label every session engine, egress proxy, and guard toolchain image it builds with `io.hull.product=<profile.name>` so that different wrappers on the same Podman engine produce distinct immutable image IDs while sharing underlying filesystem layers. Before reusing an existing engine, proxy, or guard toolchain image, setup SHALL verify that the image carries `io.hull.product=<profile.name>`, and SHALL build a wrapper-labeled image when the label is missing or names another product.

#### Scenario: Two wrappers on the same engine get distinct image IDs
- **WHEN** two different wrappers (for example `hull-cobalt` and `hull-slate`) run setup on the same Podman engine with identical shared build inputs
- **THEN** each wrapper builds its engine, egress proxy, and guard toolchain images with `--label io.hull.product=<wrapper>`
- **AND** the resulting image IDs differ between the two wrappers so `podman ps` lists each session's engine and egress containers under its own wrapper's tags

#### Scenario: Reuse migrates off a pre-existing unlabeled shared image
- **WHEN** an existing installation recorded an engine, proxy, or guard toolchain image ID built before per-wrapper product labels existed and the operator reruns `--hull-advanced-setup` declining refresh
- **THEN** setup detects that the recorded image lacks `io.hull.product=<profile.name>` and rebuilds it with that label rather than reusing the unlabeled shared image

#### Scenario: Reuse accepts a matching labeled image
- **WHEN** an installation reruns `--hull-advanced-setup` declining refresh with unchanged inputs and the previously recorded engine, proxy, or guard toolchain image carries `io.hull.product=<profile.name>`
- **THEN** setup reuses that image ID and tags it for the new candidate release

#### Scenario: Engine capability label is preserved
- **WHEN** setup builds the session container engine image with `io.hull.product=<profile.name>`
- **THEN** the engine image retains its `io.containers.capabilities` label unchanged

## MODIFIED Requirements

### Requirement: Release tags on reused images
Setup SHALL tag every image that a candidate release uses with that release's `setup-<release>` tag, under the profile's image name for the image's kind, whether it built or reused the image. This covers the runtime, engine and proxy images, and the toolchain image when the candidate compiles the guard with it. Setup SHALL keep the image's other tags, and these tags SHALL belong to the candidate like the tags of the images it builds.

#### Scenario: Reused proxy image
- **WHEN** setup reuses the previous release's proxy image for a mirror or provider candidate
- **THEN** the image gains the candidate's `<proxy image>:setup-<release>` tag and keeps its earlier tags from retained releases
- **AND** the setup output reports the prepared proxy image tag

#### Scenario: Existing toolchain image compiles the guard
- **WHEN** setup compiles the guard of a restricted candidate with an existing toolchain image
- **THEN** the image gains the candidate's `<toolchain image>:setup-<release>` tag and keeps its earlier tags
- **AND** the setup output reports the prepared toolchain image tag

#### Scenario: Guard binary reused
- **WHEN** setup copies the previous release's guard because its sources are unchanged
- **THEN** it neither runs nor tags a toolchain image for the candidate

#### Scenario: Candidate with reused images is not activated
- **WHEN** setup fails, is cancelled or is interrupted after it tagged reused proxy or toolchain images for its candidate
- **THEN** it removes those candidate tags together with the others it created, and the images keep their earlier tags

### Requirement: Manual tag removal keeps in-use images
The setup guide SHALL describe a manual removal of earlier `setup-*` tags that keeps every tag a release names and every tag of an image a release records by ID. It SHALL consider every release of every installation root, of every wrapper that uses the same Podman engine. The guide SHALL explain that each wrapper builds its own image IDs for proxy, engine, and guard toolchain images (sharing filesystem layers on disk) while multiple releases of the same wrapper may still share an image ID.

#### Scenario: Image shared by multiple releases of a wrapper
- **WHEN** two retained releases of a wrapper record the same proxy or engine image ID
- **THEN** the guide's commands list none of that image's tags for removal

#### Scenario: Proxy image shared by two wrappers
- **WHEN** pre-migration releases of two wrappers still record the same unlabeled proxy image ID, and only tags created by earlier releases name that image
- **THEN** the guide's commands list none of that image's tags for removal

#### Scenario: Runtime tag named by a release
- **WHEN** a release's preferences name a runtime image tag
- **THEN** the guide's commands do not list that tag for removal

#### Scenario: Tag of an abandoned run
- **WHEN** a `setup-*` tag names an image that no release names or records
- **THEN** the guide's commands list that tag as removable, and removing it does not delete the image

#### Scenario: Another wrapper's tag in the container list
- **WHEN** an operator sees a pre-migration egress or engine container listed under another wrapper's tag or wants to inspect a container's immutable image ID
- **THEN** the guide explains that per-wrapper `io.hull.product` labels isolate newly built images by wrapper and shows how to read each container's image ID and repository tags directly
