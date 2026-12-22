# Design

## Context

See `proposal.md` for the motivation. The current state is as follows.

- **Host rule:** `release-cycles`, `reference-propagation` and `change-validation` name WSL and the native Linux host. So do the texts that repeat the rule:
  - in `AGENTS.md`, the "After closure" bullet, which `tools/parity.py` copies to the six wrappers, and two sentences of "Shared and agent-specific files";
  - `docs/release-cycles.md` ("Host runs and patch releases");
  - `docs/propagation.md`: "Releases", the checklist description, steps 3 and 5;
  - the header of `tools/release-run.sh`;
  - the follow-up line of `tools/propagate.py`, checked by two cases in `tests/test_propagate.py`;
  - the Purpose lines of the `release-runner` and `adoption-runner` main specs.
- **Runners:** `tools/release-run.sh` and `tools/adoption-run.sh` share `tools/run-common.sh`:
  - the release runner's tag gate and both preflights call `git` on the checkout;
  - the unit entry runs on the host's Python when it is 3.11 or later;
  - each run writes `~/sbx-logs-…` and its `.tar.gz` in the home directory of the host where it runs.
- **macOS Podman Machine** (record "Runtime modes on the macOS Podman Machine", `main` `839729d`):
  - the `hull` machine runs a Fedora kernel `aarch64` with SELinux enforcing, rootless Podman 6.2.1 and host Python 3.15.2;
  - phase 1 ran as user `core` through `podman machine ssh hull 'systemd-run --user …'`, from a clone in a directory that the Mac shares with the machine.
- **Rocky Linux 9 UBI Init sample:** three files pin the `amd64` child `0e02ee0d…`:
  - `tests/systemd-sample.Containerfile`, the recipe of the systemd sample, which `tests/test_runtime.py` builds offline;
  - `ROCKY` in `tests/mirror_rpm_runtime.py`;
  - the Rocky target of `tests/fixtures/mirror-molecule/molecule/default/targets.yml`.

  The `arm64` child `583f3198…`, admitted on the same day ("Change `refresh-rocky-test-sample`"), appears only in the ARM64 nested systemd check of `docs/setup.md`. `tools/update-inputs.json` tracks the three `amd64` locations under `rocky-sample`.
- **Guard fixture:** `tests/guard_runtime_fixture.py` is shared, and runs behind the production guard in `test_production_filter_and_landlock_on_real_rootless_kernel`. It hard-codes the x86_64 `socket` number 41, the x32 alias `0x40000000 | 41` and an i386 `int 0x80` step. The guard itself supports both architectures: `network/guard_seccomp.h` checks the native audit architecture first, then denies every number with bit `0x40000000`, and takes the other numbers from `<sys/syscall.h>`.
- **Runtime harness:** each repository has its own `tests/run-runtime.sh`. It mounts the engine's Unix socket into one runner container, which runs the tests. There are three forms:
  - `hull-core`, `hull-amber` and `hull-opal` read the socket path from `podman info`;
  - `hull-jade` and `hull-slate` resolve it through `podman --remote`;
  - `hull-cobalt` and `hull-quartz` check the engine first and use a runner image of their own.

  None sets a label option. Only `hull-quartz` passes on the sample overrides:

  | Repository | Overrides its tests read | Passed on today |
  | --- | --- | --- |
  | `hull-core` | `HULL_TEST_ENGINE_SAMPLE`, `HULL_TEST_SYSTEMD_SAMPLE` | none |
  | `hull-amber`, `hull-cobalt`, `hull-jade` | `HULL_TEST_ENGINE_SAMPLE` | none |
  | `hull-opal` | none | none |
  | `hull-quartz` | both | both |
  | `hull-slate` | both | none |
- **Qualification reports:** `fingerprint()` in `network/qualification_records.py` marks a report reusable only when neither SELinux nor AppArmor is active. Otherwise every launch requalifies and rewrites the report, with a new `measured_at` and, with an engine, a new `engine_cgroup`. `test_fresh_offline_new_terminal_rerun_and_failed_update` and the wrappers' setup runtime cases compare the report's bytes.
- **Fake engines:** `FAKE_PODMAN_TEMPLATE` in the shared `tests/test_setup.py` reports `"arch": "amd64"` and the image platform `linux amd64`. Every wrapper's `tests/test_setup_wrapper.py` imports that template. `hull-quartz` patches its `arch` to the host's, but `hull-cobalt` does not. `tests/test_session.py` uses an `amd64` platform record and expects `filter=native-x86_64-v1`. `platform_check.validate()` refuses an engine whose architecture differs from the host's. `tests/fake_podman.py` already reports the host's.
- **Wrapper engine samples:** `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` default `SAMPLE` to `alpine@sha256:c64c687c…`. That is the `amd64` child of Alpine 3.20, which `hull-core` left in "Change `migrate-guard-compiler-alpine`". The update inventory does not track it. `hull-opal` has no engine sample.

### Spikes

- **S1. Which syscall numbers must the fixture use on `aarch64`?**
  - Environment: this session on 2026-12-22, a wrapper session on the operator's Mac. The kernel is `7.2.11-300.fc45.aarch64`, and the session is unrestricted, with only the OCI seccomp filter.
  - Command: `python3 -I -c` with `ctypes` `syscall()` calls for 198 and 41 with `AF_INET` and `AF_UNIX`, for `0x40000000 | 198`, and for 425 and 438.
  - Result:
    - 198 returned a socket for both families, so 198 is `socket`;
    - 41 failed with `EFAULT`: it is `pivot_root` on `aarch64`, which explains the recorded `(41, 14)`;
    - `0x40000000 | 198` and 425 failed with `ENOSYS`, and 438 with `EBADF`. The io_uring and `pidfd_getfd` numbers are the generic ones, the same on both architectures.

    Without the guard, none of these calls returns `EPERM`. So an `EPERM` behind the guard comes from the guard's filter.

## Goals / Non-Goals

**Goals:**
- After this change, every mode can run in full on both release hosts, as far as the known defects go. The follow-up runs confirm it.
- One rule, worded the same way in specs, guides, tools and `AGENTS.md`.

**Non-Goals:**
- No change to product behavior, runner code paths other than their comments, or upstream pins beyond aligning the wrappers to pins already admitted.
- No support change for the native Linux host or the Rocky 9 lab host. They keep their documentation, and the runners still work there.

## Decisions

### D1. Release hosts and their wording

The two release hosts are WSL (`x86_64`) and the macOS Podman Machine (`aarch64`, SELinux enforcing). Together they cover both release architectures, and SELinux, on the hosts where the family is used.
- **Release runs:** `tools/release-run.sh` runs on both hosts at every product release.
- **Adoption runs:** `tools/adoption-run.sh` runs once per wrapper, on WSL or on the macOS Podman Machine, where the wrapper is used. The user chose this on 2026-12-22.

The texts use "WSL and the macOS Podman Machine" where they list the hosts, and "release hosts" where a requirement is near the 500-character limit. "Release hosts verify a tag after it is created" is one such requirement, at 500 characters on `main`. `release-cycles` defines the term in "Host runs follow the release tags".

`reference-propagation` renames "Native hosts verify a tag after it is created" to "Release hosts verify a tag after it is created". The scenario "Both native hosts" keeps its name: `openspec validate` refuses a MODIFIED block that drops a scenario of the current spec. The scenario's text names the two release hosts.

The Purpose lines of `release-runner` and `adoption-runner` name "WSL or a native Linux host". A delta cannot change a Purpose, so the implementation edits those two lines in the main specs. Their requirements describe the runners' behavior on any host, including the Rocky 9 lab host fallback, and stay as they are.

Alternatives considered:
- Keep the native Linux host as a third host: rejected by the user's decision. It serves no priority use case.
- Run the adoption runs on WSL only: offered to the user and declined. The Mac is where some wrappers are used.

### D2. Runs on the macOS Podman Machine

- **Clones:** the `hull-core` clone and the wrapper clones live on the Mac, in a directory under the home directory that the `hull` machine shares at the same path. They survive a machine recreation. The operator updates them with `git fetch` and `git switch --detach` as on WSL.
- **Where the runner runs:** inside the machine, as its default user, through `podman machine ssh hull`. Phase 1 used `systemd-run --user --same-dir --collect --unit=<name>`, so a dropped SSH connection does not stop the run. `journalctl --user -f -u <name>` follows it.
- **Images:** the runner builds without pulling base images, and a skip that asks to prepare an image fails the run. So the procedure first pulls by digest:
  - the bases of the images that the runner builds;
  - the `arm64` samples: the Alpine child `b5ac4df5…` and the Rocky Linux child `583f3198…`.
- **Archive:** after the run, the procedure copies the `.tar.gz` from the machine's home directory to the Mac. The record cites only that copy, because anything inside the machine may be deleted.

The procedure assumes that the machine provides Bash, Git, Python 3.11 or later, GNU tar and coreutils, and the rootless Podman service. Phase 1 used all of these except Git. The user chose on 2026-12-22 to assume Git is present: the first release run on the Mac verifies it.

Alternatives considered:
- A log-root option for the runners: rejected. It changes runner code and the `release-runner` spec ("in the home directory"), and the archive must still leave the machine. One copy command does the same.
- Clones inside the machine: rejected. A machine recreation loses them, and updating them would need the machine's Git for fetching too.

### D3. Rocky Linux sample for each architecture

- **Recipes:** `tests/systemd-sample.Containerfile` becomes two recipes, as the `rocky9-systemd-toolchain` kit names its recipes:
  - `tests/systemd-sample.x86_64.Containerfile`, from `0e02ee0d…`;
  - `tests/systemd-sample.aarch64.Containerfile`, from `583f3198…`.

  `systemd_sample()` in `tests/test_runtime.py` picks the recipe for `platform.machine()`, with `arm64` as an alias of `aarch64`. On any other architecture it skips with a reason that names the architecture. The built fixture is still tagged with the hash of the chosen recipe.
- **Recipe checks:** `tests/test_image_pins.py` applies the current checks to both recipes. It also requires that the two recipes differ only in their `FROM` digest, so they cannot drift apart.
- **RPM runner:** `tests/mirror_rpm_runtime.py` holds `ROCKY_IMAGES`, a table by architecture in the same form as `DEFAULT_SAMPLES`. Its default image list starts with the host's entry.
- **Molecule target:** `targets.yml` holds a `rocky_images` map by architecture. The Rocky target's image reads `rocky_images[lookup('ansible.builtin.pipe', 'uname -m')]`, because the scenario plays run with `gather_facts: false`. The controller runs in the session, and the session engine has the same architecture as the session.
- **Inventory:** the `rocky-sample` input in `tools/update-inputs.json` keeps its three `amd64` locations, with the new paths and patterns. It gains an `arm64` location for each of them. The `owner` location becomes the `x86_64` recipe, and `PINNED_HELPERS` in `tests/test_update_check.py` names the two recipes.
- **Guide:** in `docs/setup.md`, the ARM64 nested systemd check runs the case without an override, because the default now selects the `arm64` recipe. The pull command still names the `arm64` digest. The RPM runner and Molecule text says that both pick the image of the host's architecture.

No pin moves: both digests were admitted on 2026-12-19.

Alternatives considered:
- Pin the multi-architecture index digest in one recipe: rejected. Whether a `--pull=never` build resolves a local image by its index digest was not verified. The update inventory also tracks children for this input.
- `podman build --from <base>` with a table in Python: rejected. The recipe would then no longer state its base.

### D4. Guard fixture on `aarch64`

The fixture reads `os.uname().machine` once:
- **Syscall numbers:** a table gives the native `socket` number, 41 on `x86_64` and 198 on `aarch64`. Every literal 41 uses that value, including the x32 alias `0x40000000 | socket` and the high-bit truncation check. The guard denies the `0x40000000` range before the kernel sees it, on both architectures, and S1 shows that the kernel alone answers `ENOSYS` there.
- **Generic numbers:** the io_uring numbers 425 to 427 and `pidfd_getfd` 438 stay as they are.
- **i386 step:** the `int 0x80` step runs only on `x86_64`. Apple Silicon cannot run AArch32 code, so no process on the Mac can make a compat syscall. The filter's first instruction, the native audit-architecture check, is covered by the source checks of `tests/test_guard.py`.
- **Output:** the fixture's JSON gains `arch` and `compat_abi`. `compat_abi` is `denied` on `x86_64` and `not applicable` on `aarch64`.

Alternative considered: skip the case on `aarch64`. Rejected: the Mac would lose the only production check of the filter and Landlock together.

### D5. Runner container under SELinux

Each `tests/run-runtime.sh` asks the engine `podman info --format '{{.Host.Security.SELinuxEnabled}}'` through the client it already uses. When the answer is `true`, it adds `--security-opt label=disable` to the one `podman run` that mounts the engine socket. Other containers keep their labels: the copy container of `hull-core`, and every container that the tests start through the socket. On an engine without SELinux, the argument list does not change.

The runner container already holds the engine socket. That gives it full control of the engine, including starting containers without labels. So its own label confinement protects nothing more. Phase 1 had the same effect with `CONTAINERS_CONF_OVERRIDE` and `label = false` for that container. The explicit option is easier to see and to review.

Alternatives considered:
- Relabel the socket with `:z` or `chcon`: rejected. The repository never relabels host paths automatically, and the service may reset the label when it restarts.
- A local SELinux policy module: rejected. It needs root in the machine, changes the host policy, and is lost when the machine is recreated.

### D6. Sample overrides passed on

Each runner builds an optional `--env NAME=value` list, as `hull-quartz` already does. Each name in the list is a `HULL_TEST_*_SAMPLE` variable that its tests read (table above) and that is set and not empty. `hull-opal` reads none and gets nothing to pass on. Unset overrides add no argument, so the tests keep their defaults.

### D7. Report check when the report is not reusable

`tests/test_setup_runtime.py` in `hull-core` and in each wrapper gets a helper. It takes the report bytes saved earlier and the report path:
- when the saved report has `reusable: true`, it requires the same bytes, as today;
- otherwise, it requires that `schema`, `identity`, `fingerprint`, `checks` and `reusable` are equal, and that the file keeps mode `0600`. It ignores `measured_at` and `engine_cgroup`.

Every byte comparison of a qualification report in those files uses the helper.

The cases check that a later setup or a failed update leaves the old release's qualification as it was. `AGENTS.md` states that an unobservable LSM identity requires requalification at each launch. So the new measurement is expected, and what must stay the same is the identity.

Alternatives considered:
- Skip the comparison under SELinux: rejected. The case would lose its point on the Mac.
- Force a reusable report in the test: rejected. It would test a path that production does not take.

### D8. Fake engines follow the host

- **`tests/test_setup.py`:** the fake engine of `FAKE_PODMAN_TEMPLATE` reports `{'x86_64': 'amd64', 'aarch64': 'arm64'}` for `os.uname().machine`, as `tests/fake_podman.py` does. The default image platform becomes `linux <that architecture>`. Cases that set `SETUP_TEST_IMAGE_PLATFORM` keep their values.
- **`tests/test_session.py`:** its platform record takes the same architecture, and the expected filter comes from `GUARD_FILTERS` in `network/revisions.py`.

These are shared tests, so the wrappers receive them with the next tag:
- `hull-cobalt`'s setup case on `aarch64` then passes. This closes the open item "`hull-cobalt` fake engine architecture";
- `hull-quartz`'s replacement of `'arch':'amd64'` then matches nothing, and that adoption removes it.

### D9. Wrapper engine samples

In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, `SAMPLE` in `tests/test_runtime.py` takes the `DEFAULT_SAMPLES` table of `hull-core`. The table maps `x86_64` to `4982316…` and `aarch64` and `arm64` to `b5ac4df5…`. `HULL_TEST_ENGINE_SAMPLE` still overrides it. These are the Alpine 3.25.1 children admitted in "Change `migrate-guard-compiler-alpine`" for the same use. The `alpine` input of `tools/update-inputs.json` gains each wrapper's three lines as `owner: false` locations, so the next update check moves them with `hull-core`. The wrapper records cite that admission.

## Risks / Trade-offs

- [Git is missing in the machine image] → The user chose to assume it is present. The first release run on the Mac shows it: the tag gate stops with exit 2 before it writes anything. A new change then decides.
- [Git on `virtiofs` misbehaves inside the machine, as it does in sessions (shared memory, "Git clone on `virtiofs`")] → The tag gate stops before writing anything, and a rerun is safe. If the problem persists, the follow-up records it and a new change moves the clones.
- [The unit entry has never run from a shared clone on the machine host] → `run_unit` puts `HULL_TEST_TMPDIR` in the machine's home directory, on native storage. The first release run answers the rest.
- [`label=disable` widens the runner] → The runner already holds the engine socket. The option applies only on SELinux engines, and the containers under test keep their labels.
- [Two recipes can drift] → `test_image_pins` requires that they differ only in the digest, and the inventory tracks both.
- [The wrapper sample moves from Alpine 3.20 to 3.25.1 on `x86_64` too] → It is the pin that `hull-core`'s own `SessionEngineTests` use since 2026-12-19. The release procedure lists it among the images to pull.
- [Defects that no run has found yet on the Mac: the guard observer under SELinux, the `AF_VSOCK` refusal] → The release runs show them. A new change decides, as `open-items.md` already states.
- [The shared test fixes reach the wrappers only through the next tag] → An adoption run on the Mac before that adoption still fails `hull-cobalt`'s setup case. The next release's adoption runs start at the new tag anyway.

## Migration Plan

- **Pending entries:** older records list host runs on the native Linux host as pending, for example "Release `hull-ref-20`", "Release `hull-ref-21`" and "Product release v1.2.0". The open items review already resolves them to the host runs of the next product release. The `hull-core` record of this change states that those runs happen on WSL and on the macOS Podman Machine, and names no native Linux run. Closed records are not edited.
- **Shared memory:** `open-items.md` loses the candidate "Host runs on WSL and macOS". Its host-run item drops the native Linux host and names the new procedure. The `hull-cobalt` item points to the next adoption. `status.md`'s operator hosts line names the macOS Podman Machine as a release host.
- **Rollback:** reverting the merges restores the native Linux wording and the old harness. No product or installation depends on them.
