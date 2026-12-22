# Proposal

## Why

The family's use cases run mostly on Windows and macOS. On 2026-12-22 the user therefore decided that the host runs of each product release move from the native Linux host to the macOS Podman Machine ("Open items review (2026-12-22)" in `docs/validation.md`). Until this change lands, the requirement still names the native Linux host. The Apple Silicon machine also cannot pass every mode yet. Phase 1 on `main` `839729d` ("Runtime modes on the macOS Podman Machine") and the `--guard` runs of "Release `hull-ref-20`" and "Release `hull-ref-21`" found these harness defects on `aarch64` and under SELinux:
- **Rocky Linux sample:** the test sample default is still the `linux/amd64` child, in the systemd recipe, the RPM runner and the Molecule target. The admitted `arm64` child appears only in `docs/setup.md`.
- **Guard fixture:** `tests/guard_runtime_fixture.py` uses x86_64 syscall numbers and an i386 `int 0x80` step. On `aarch64`, `test_production_filter_and_landlock_on_real_rootless_kernel` fails at `(41, 14)`.
- **Runtime harness:** under SELinux, the runner container of `tests/run-runtime.sh` cannot reach the engine socket. The runner also drops the `HULL_TEST_*_SAMPLE` overrides.
- **Setup runtime test:** `test_setup_runtime` expects the first release's qualification report to stay byte-identical. Under SELinux a report is not reusable, so every launch rewrites it.
- **Fake engine:** the fake engines of `tests/test_setup.py` and `tests/test_session.py` report `amd64`. On `aarch64`, the restricted-platform rules refuse them, so `--setup` and the unit entry fail there.

The user also chose to let the wrapper adoption runs use the Mac (2026-12-22). The six wrappers' own runtime harnesses have the same defects, so the change fixes them as well.

## What Changes

- **Release hosts:** after the `vX.Y.Z` tags, `tools/release-run.sh` runs at the release's reference tag on WSL (`x86_64`) and on the macOS Podman Machine (`aarch64`, SELinux enforcing). `tools/adoption-run.sh` runs for each wrapper on WSL or on the macOS Podman Machine. The native Linux host keeps its documentation and its support. It loses only its run in each release.
- **Texts that repeat the rule:**
  - `AGENTS.md`: the "After closure" bullet of "Change workflow and validation environments", which family parity copies to the six wrappers, and the host-run sentences of "Shared and agent-specific files";
  - `docs/release-cycles.md` ("Host runs and patch releases");
  - `docs/propagation.md`: "Releases", steps 3 and 5, and the checklist description;
  - the header comment of `tools/release-run.sh`;
  - the follow-up line that `tools/propagate.py` prints.
- **macOS run procedure:** `docs/propagation.md` gains the steps for the Mac:
  - the clones live on the Mac, in a directory the machine shares, and the runners run inside the `hull` machine;
  - the samples for `arm64` are pulled by digest before the run;
  - the archive is copied to the Mac before the record cites it, because anything inside the machine may be deleted.
- **Rocky Linux sample for each architecture:** `tests/systemd-sample.Containerfile` becomes one recipe per architecture, `tests/systemd-sample.x86_64.Containerfile` and `tests/systemd-sample.aarch64.Containerfile`. The RPM runner and the Molecule target choose their default by the host's architecture. Both digests were admitted on 2026-12-19 (`refresh-rocky-test-sample`), so no pin moves. `tools/update-inputs.json` tracks the `arm64` locations.
- **Guard fixture on `aarch64`:** the fixture takes its syscall numbers from the host's architecture. Its i386 `int 0x80` step runs only on `x86_64`, and on `aarch64` the fixture reports that step as not applicable.
- **Runtime harness under SELinux (`hull-core` and the six wrappers):**
  - when the engine reports SELinux enabled, `tests/run-runtime.sh` runs its runner container with `--security-opt label=disable`. That container holds the engine socket. The containers the tests start keep their SELinux labels;
  - the runner passes on the `HULL_TEST_*_SAMPLE` overrides that the tests read.
- **Report check in `test_setup_runtime.py` (`hull-core` and the six wrappers):** when the report is not reusable, the test compares its identity, fingerprint and checks instead of its bytes.
- **Architecture of the fake engines:** the shared `tests/test_setup.py` and `tests/test_session.py` report the host's architecture and expect its guard filter. The same template is the fake engine of each wrapper's `tests/test_setup_wrapper.py`. So the `hull-cobalt` defect "fake engine architecture" resolves when `hull-cobalt` adopts the next tag.
- **Wrapper engine samples:** `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` use the stale `amd64` Alpine sample `c64c687c…`, which the update inventory does not track. They move to the `amd64` and `arm64` children that `hull-core` pins, and the inventory gains their locations.
- **Out of scope:**
  - creating the next `hull-ref` tag and the wrapper adoptions, which carry the shared test fixes. They follow in the continuous cycle;
  - the guard observer under SELinux and the `AF_VSOCK` refusal in the session engine. The release runs check them; if they fail there, a new change decides;
  - a default systemd sample for `hull-quartz` and `hull-slate`, whose cases still need `HULL_TEST_SYSTEMD_SAMPLE`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-cycles`:
  - "Host runs follow the release tags" names WSL and the macOS Podman Machine. It also names the host of the adoption runs, and requires the archive to be kept off the machine;
  - new requirement "Test harness runs on both release hosts": tests and runner modes run on `x86_64` and `aarch64` and under SELinux. Default samples follow the host's architecture, the runner passes on the sample overrides, and only the runner container may drop SELinux labels.
- `reference-propagation`:
  - "Native hosts verify a tag after it is created" is renamed "Release hosts verify a tag after it is created", and names WSL and the macOS Podman Machine;
  - "Reference runs the adoption suites before tagging": its scenarios name the release hosts;
  - "Adoption validation perimeter" and "Report separates the follow-up after closure" name WSL or the macOS Podman Machine for `tools/adoption-run.sh`.
- `change-validation`:
  - "A started change closes in the working session" lists the macOS Podman Machine among the other environments;
  - in "Follow-up after closure", the scenario "Release covers the host runs" names the release hosts.

## Impact

- **`hull-core`:**
  - documents: `AGENTS.md`, `docs/release-cycles.md`, `docs/propagation.md`, `docs/setup.md` (the ARM64 nested systemd check and the RPM and Molecule text), `CHANGELOG.md` and the `docs/validation.md` record;
  - tools: the comments in `tools/release-run.sh`, the follow-up line in `tools/propagate.py`, and the Rocky and Alpine locations in `tools/update-inputs.json`;
  - tests:
    - `tests/run-runtime.sh` and `tests/test_setup_runtime.py`;
    - `tests/test_runtime.py`, `tests/test_image_pins.py` and the two systemd recipes;
    - `tests/mirror_rpm_runtime.py` and `tests/fixtures/mirror-molecule/molecule/default/targets.yml`;
    - `tests/test_update_check.py` and `tests/test_propagate.py`;
    - the shared `tests/guard_runtime_fixture.py`, `tests/test_setup.py` and `tests/test_session.py`;
  - main specs: the Purpose lines of `release-runner` and `adoption-runner`, which name the native Linux host and have no delta form;
  - shared memory: `open-items.md`, `status.md` and the index.
- **Each wrapper (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`):**
  - its own `tests/run-runtime.sh` and `tests/test_setup_runtime.py`;
  - `tests/test_runtime.py`, except in `hull-opal`;
  - its `docs/validation.md` record;
  - the `AGENTS.md` section, which family parity rewrites.
- **Products:** no behavior or pin of a shipped product changes. The changes are in tests, procedures and records. `CHANGELOG.md` of `hull-core` gains one entry, for the user guide `docs/setup.md`.
- **Operators:**
  - the next product release lists its pending host runs for WSL and the macOS Podman Machine;
  - the wrappers get the shared test fixes when they adopt the next tag.
