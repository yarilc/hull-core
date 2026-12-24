# Spec Delta

## MODIFIED Requirements

### Requirement: One inventory of pinned inputs
`tools/update-inputs.json` in `hull-core` SHALL declare every pinned upstream input of the 17 family repositories. An entry SHALL name its group, `products` or `kits`, and its source. It SHALL also name its release line or stability channel, and the locations that hold its pin. One location SHALL be the owner. The others SHALL be copies that hold the same pin. Each location SHALL give a repository, a path and a pattern that reads the pin.

#### Scenario: Runtime base of the seven products
- **WHEN** `hull-core` and the six wrappers pin the same `node:24-bookworm-slim` digest in their own `Containerfile`
- **THEN** the inventory holds one input with seven locations, and the owner is `hull-core`

#### Scenario: One release pinned in several forms
- **WHEN** `network/guard-build.Containerfile` pins the Alpine 3.25.1 index digest, and the shared `tests/engine_runtime_cases.py` pins its `amd64` and `arm64` children
- **THEN** the inventory holds one input with these three locations, each pattern naming the form it reads

#### Scenario: Shared file in the kits
- **WHEN** the kit workflows pin `actions/checkout` through their copy of `toolchain-kit/.github/workflows/ci.yml`
- **THEN** the owner location is that file in `hull-core`, and the kit copies are copies of it
