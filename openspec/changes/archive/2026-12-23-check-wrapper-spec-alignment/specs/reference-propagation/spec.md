# Spec Delta

## ADDED Requirements

### Requirement: Applied run writes the requirement manifest
An applied run SHALL write the target's `openspec/reference-requirements.json` from the reference's main specs and `tools/spec-classes.json` at the new tag. A failed run SHALL restore or remove it with the other written files. The tool SHALL refuse a target whose manifest differs from what the old tag gives. A target with no manifest SHALL be accepted only when the old tag has no `tools/spec-classes.json`.

#### Scenario: First adoption with the check
- **WHEN** a wrapper that pins `hull-ref-22`, which has no capability classes, adopts `hull-ref-23` with `--apply`
- **THEN** the tool accepts the target without a manifest, and writes one that names `hull-ref-23`

#### Scenario: Hand-edited manifest
- **WHEN** a digest in the target's manifest differs from the digest of that requirement at the old tag
- **THEN** the tool exits nonzero, names the capability and the requirement, and writes nothing

#### Scenario: Failure after the manifest was written
- **WHEN** an applied run fails after it wrote the manifest
- **THEN** the rollback leaves the manifest as it was before the run, or removes it if the run created it

### Requirement: Plan lists the requirement work
The plan SHALL list each departure that the wrapper check would report against the new tag, with its capability, requirement and kind of departure. Each item SHALL be marked `range` when the reference's text of that requirement differs between the two tags, and `before` otherwise. When nothing would be reported, the plan SHALL say so.

#### Scenario: Requirement added in the range
- **WHEN** the range adds `session-container-engine` "Nested containers have no default task limit", which the target lacks
- **THEN** the plan lists it as missing, marked `range`

#### Scenario: Departure older than the range
- **WHEN** the target's `network-egress` text of a requirement differs from the reference at both tags, and no exception covers it
- **THEN** the plan lists it as different, marked `before`

#### Scenario: Exception made stale by the range
- **WHEN** the range modifies a requirement that the target declares as a `variant`
- **THEN** the plan lists the entry as stale, marked `range`

## MODIFIED Requirements

### Requirement: Reference changes of the range
The plan SHALL list each OpenSpec change of this repository whose directory a commit between the tags touched. For each change it SHALL give:
- its location at this checkout's `HEAD`, archived or active;
- whether it was still active at the new tag, whose main specs then lack its deltas;
- its delta spec files;
- the capabilities among them that `tools/spec-classes.json` classes as `family`, marked as not in the target.

#### Scenario: Changes archived after the tag
- **WHEN** the range from `hull-ref-35` to `hull-ref-36` holds `support-nested-systemd-containers` and `declare-engine-image-capabilities`, and both were archived later
- **THEN** the plan lists both with their archive directories and their `session-container-engine` deltas
- **AND** marks both as active at the new tag

#### Scenario: Reference-only capability
- **WHEN** a change of the range has a delta for `reference-propagation`, which `tools/spec-classes.json` classes as `family`
- **THEN** the plan marks that delta as not in the target

#### Scenario: Product capability the target lacks
- **WHEN** a change of the range has a delta for `wrapper-help`, a `product` capability that the target has no main spec for
- **THEN** the plan does not mark the delta as not in the target, and its requirement work lists the capability as missing

#### Scenario: Change still active
- **WHEN** a change of the range is still active at `HEAD`
- **THEN** the plan lists it as active

### Requirement: Adoptions are maintenance updates
A wrapper SHALL adopt each new `hull-ref` tag in the continuous cycle as a maintenance update, with no OpenSpec change. The adoption SHALL bring the wrapper's product capabilities to the reference's main specs at the new tag, with the wrapper's names and its declared exceptions. The wrapper check SHALL pass before the adoption merges. An adoption that needs a design decision of its own in the wrapper SHALL be a planned change in that wrapper.

#### Scenario: Range with a delta for a wrapper capability
- **WHEN** the plan lists `session-container-engine` "Nested containers have no default task limit" as missing, marked `range`
- **THEN** the adoption branch adds it to the wrapper's main spec with the wrapper's names, and its record names the reference change

#### Scenario: Reference-only capability
- **WHEN** a reference change of the range has a delta marked `[not in target]`
- **THEN** the adoption leaves the wrapper's specs unchanged for that capability

#### Scenario: Change archived after the tag
- **WHEN** a change of the range was still active at the new tag, so the tag's main specs lack its delta
- **THEN** the adoption does not transcribe that delta, and the requirement reaches the wrapper with the first tag whose main specs hold it

#### Scenario: Variant made stale
- **WHEN** the new tag modifies a requirement that the wrapper declares as a `variant`
- **THEN** the adoption reviews the wrapper's text against the new reference text. It either updates the entry's digest and reason, or takes the reference text and removes the entry

#### Scenario: Adoption that needs a decision
- **WHEN** an adopted tag removes a hook whose replacement in the wrapper has more than one reasonable form
- **THEN** the wrapper opens a planned change for the adoption, and the tag is adopted through it
