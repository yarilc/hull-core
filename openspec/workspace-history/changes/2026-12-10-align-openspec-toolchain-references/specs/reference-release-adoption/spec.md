## MODIFIED Requirements

### Requirement: Adoption carries required wrapper migrations

Every wrapper SHALL complete the runtime, image and operator documentation migrations required by the adopted reference release. The wrapper's validation record SHALL distinguish checks run in the working session, reference evidence for shared checks and host follow-up.

#### Scenario: The reference moves a bundled tool into the toolchain library

- **WHEN** a wrapper adopts a reference release that removes bundled OpenSpec in favor of a schema 3 toolchain
- **THEN** its rebuilt base runtime image omits bundled OpenSpec and the launcher accepts the supported schema 3 recipe with persistent state
- **AND** its guides describe how to register the kit and resolve any overlap with wrapper-owned state

#### Scenario: Current documentation reflects the OpenSpec migration

- **WHEN** a current Hull guide or wrapper specification mentions OpenSpec in the context of image contents, image maintenance, or session state after the migration
- **THEN** the image inventory and update procedure describe the inputs and commands provided by the wrapper image
- **AND** the guide or specification describes OpenSpec availability through the standalone kit registered by the operator
- **AND** any OpenSpec persistence it describes follows the declared toolchain state and the selected session state mode
