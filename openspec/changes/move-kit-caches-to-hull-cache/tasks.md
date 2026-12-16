# Tasks

Scratch for this change goes under `.scratch/move-kit-caches/` in the workspace root. The spike module from design S1 is already there and is removed with the rest of the scratch at the end.

## 1. Preparation

- [x] 1.1 Create the branch `move-kit-caches-to-hull-cache` from a clean `main` in hull-core and in each of the six kits: go, jvm, node, python, rust and rocky9-systemd. Write the scratch scripts:
  - `validate-recipes.sh <recipe>...` calls `hull-core`'s `toolchains.validate_recipe` on each recipe (design S4). It also fails, naming the recipe and the variable, when an `env` value names a path below `/tmp`, `/var/tmp` or `/hull-home`, or sets `TMPDIR`.
  - `scratch-library.sh <kit>` builds a scratch library under `.scratch/move-kit-caches/library/` for that kit's toolchains (design D9). Each toolchain gets an `env.sh` generated from the kit checkout's recipe for this architecture by `hull-core`'s `env_script`, with the library path in place of `/toolchains`, plus links to the other files of the installed `/toolchains/<name>`. That includes `java21`, which maven3.9 requires and whose `JAVA_HOME` the smoke test checks against `HULL_TOOLCHAINS_MOUNT`.
  - `kit-check.sh <kit>` writes one log per run under `.scratch/move-kit-caches/logs/`. In order, it runs:
    - the kit's `python3 -B -m unittest discover -s tests -v`, with the kit's `<KIT>_TOOLCHAIN_TEST_TMPDIR` set to a new `0700` scratch directory that it removes afterwards;
    - `bash -n` on every `tests/smoke-*.sh`;
    - `validate-recipes.sh` on both recipes of each toolchain;
    - the kit's offline smoke test with `HULL_TOOLCHAINS_MOUNT` pointing at the scratch library;
    - the same smoke test under `env -u HULL_CACHE_DIR`, which must fail with the guard's message.

  Verify:
  - `validate-recipes.sh` passes on the unchanged `java21` recipes and fails on the unchanged go recipes, naming `GOCACHE`;
  - `scratch-library.sh go`, run on the unchanged recipe, produces an `env.sh` identical to `/toolchains/go/env.sh` once `/toolchains` is replaced by the library path.

## 2. Go kit

- [x] 2.1 First, in go-toolchain, update `tests/test_build_sh.py` to the values of design D3, with the `env.sh` lines and the new note, and confirm that it fails on the unchanged recipes. Then:
  - set `GOPATH=/hull-cache/go`, `GOCACHE=/hull-scratch/go-build` and `GOTMPDIR=/hull-scratch` in `recipes/go.x86_64.json` and `recipes/go.aarch64.json`;
  - replace the `GOTMPDIR` note with one on the module cache and the per-session build cache.

  Verify that `tests/test_build_sh.py` passes.
- [x] 2.2 Add the design D7 guard to `tests/smoke-go.sh` and `tests/smoke-go-mirror.sh`, and update their value checks. `tests/smoke-go.sh` drops the workspace `GOTMPDIR`, and runs `go test`, `go build`, and `go run .` twice. Update the README: prerequisites with the minimum Hull and its in-session check (design D6), the environment list, the replaced `GOTMPDIR` section and the smoke test comment. Update the `go-toolchain` spec's recipe, README and smoke requirements and their scenarios, and add the `[Unreleased]` changelog entry. Verify that `kit-check.sh go` passes, including the guard failure, and commit on the branch.

## 3. JVM kit

- [x] 3.1 First, in jvm-toolchain, update `tests/test_build_sh.py` to the `MAVEN_OPTS` of design D4 with no jansi note, and confirm that it fails on the unchanged recipes. Then update both `maven3.9` recipes. Verify that `tests/test_build_sh.py` passes and that `java21` is unchanged.
- [x] 3.2 Add the guard to `tests/smoke-jvm.sh` and `tests/smoke-maven-mirror.sh`, and update the `MAVEN_OPTS` check. `tests/smoke-jvm.sh` also fails when `mvn -v` reports a failed native library load. Update:
  - the README: prerequisites, environment, the removed jansi note, and a note that two sessions of one project share the Maven repository and can race when they build at the same time (design, Risks);
  - the `jvm-toolchain` spec;
  - the `[Unreleased]` changelog entry;
  - the README test, which also rejects any `hull-ref-` string (design D6).

  Verify that `kit-check.sh jvm` passes, and commit on the branch.

## 4. Node kit

- [x] 4.1 First, in node-toolchain, update `tests/test_build_sh.py` to `npm_config_cache=/hull-cache/npm`, and confirm that it fails on the unchanged recipes. Then update both `node24` recipes. Verify that `tests/test_build_sh.py` passes.
- [x] 4.2 Add the guard to `tests/smoke-node.sh` and `tests/smoke-npm-mirror.sh`, and update the cache check. Update:
  - the README prerequisites and environment;
  - the `node-toolchain` spec, including the residue at lines 74 and 78 (design D11);
  - the `[Unreleased]` changelog entry.

  Verify that `kit-check.sh node` passes and that `grep -n 'hull-ref-1+' openspec/specs/node-toolchain/spec.md` prints nothing. Commit on the branch.

## 5. Python kit

- [x] 5.1 First, in python-toolchain, update `tests/test_build_sh.py` to `PIP_CACHE_DIR=/hull-cache/pip`, and confirm that it fails on the unchanged recipes. Then update both `python3.13` recipes. Verify that `tests/test_build_sh.py` passes.
- [x] 5.2 Add the guard to `tests/smoke-python.sh` and `tests/smoke-pypi-mirror.sh`, and update the cache check. Update the README prerequisites and environment, the `python-toolchain` spec, the `[Unreleased]` changelog entry, and the README test, which also rejects any `hull-ref-` string (design D6). Verify that `kit-check.sh python` passes, and commit on the branch.

## 6. Rust kit

- [x] 6.1 First, in rust-toolchain, update `tests/test_build_sh.py` to `CARGO_HOME=/hull-cache/cargo` in both recipe cases and in the `env.sh` lines, and confirm that it fails on the unchanged recipes. Then update both `rust` recipes. Verify that `tests/test_build_sh.py` passes and that the other variables are unchanged.
- [x] 6.2 Add the guard to `tests/smoke-rust.sh` and `tests/smoke-cargo-mirror.sh`, and update the `CARGO_HOME` check. Update:
  - the README prerequisites and environment;
  - the `rust-toolchain` spec, including the residue at lines 78 and 86 (design D11);
  - the `[Unreleased]` changelog entry.

  Verify that `kit-check.sh rust` passes and that `grep -n 'hull-ref-1+' openspec/specs/rust-toolchain/spec.md` prints nothing. Commit on the branch.

## 7. Rocky 9 residue

- [x] 7.1 Remove the paired references at lines 95 and 107 of `rocky9-systemd-toolchain/openspec/specs/rocky9-systemd-toolchain/spec.md` (design D11), and leave line 21 unchanged. Verify:
  - `git diff --stat` shows only that file;
  - `grep -c 'hull-ref-1+'` prints `1`;
  - the kit's `python3 -B -m unittest discover -s tests -v` still passes.

  Commit on the branch.

## 8. Verification and record

- [x] 8.1 Run `kit-check.sh` for the five kits in parallel, each on its own Haiku subagent with its own log, plus the rocky9 unit tests. Check every report against its log. In each of the six kits, also run `git diff --check main` and `grep -rn -E '/tmp/(go|go-build|m2|npm-cache|pip-cache|cargo)([^A-Za-z0-9_-]|$)' --exclude-dir=.git --exclude-dir=archive .`, which must find nothing (the pattern ends at the old cache directories, so a test path such as `/tmp/go-toolchain-untrusted-test` does not match). Run `python3 -I tools/legacy-names.py <kit>` from hull-core on each kit. Verify that every check passes, or is recorded as unavailable in the session with its reason: ShellCheck, PSScriptAnalyzer, mirror smoke tests, `--hull-toolchain add`.
- [x] 8.2 In hull-core, run `python3 -I tools/select-tests.py main HEAD` and every check it prints. Then add an entry at the top of `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the spikes S1 to S4;
  - the red and green results of the `x.1` tasks;
  - the results of 8.1, and the checks unavailable in the session;
  - the follow-up below as pending.

  Verify that `openspec validate move-kit-caches-to-hull-cache --strict` and `git diff --check main` pass. Commit on the branch, then remove `.scratch/move-kit-caches/`.

## Follow-up after closure

- Push hull-core and the six kits when the user asks, and check that every hosted CI is green. Kit CI runs ShellCheck and PSScriptAnalyzer on the changed scripts.
- On a host whose Hull wrapper is at `hull-ref-18` or later, on x86_64 and aarch64:
  - register the new recipes with `--hull-toolchain add`;
  - run each kit's offline smoke test and, in a mirror-mode session, its mirror smoke test;
  - record the results for the kit release smoke (`release-smoke.json`).
- At the next Hull product release, its changelog tells operators to update the five language kits. The kits are then released as v1.1.0, with that Hull product release in their README prerequisites and changelog in place of the session-variable wording (design D6).

## Workflow follow-up

- Archive the change after review, syncing `toolchain-kit-storage` (new). Then merge the hull-core branch and the six kit branches with `--no-ff` into their local `main`.
