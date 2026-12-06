# Tasks

## 1. Machine lease in the platform guides

- [x] 1.1 Add the section "Machine lease for host tools" to `docs/templates/macos.md.tmpl`, after the "Dedicated Podman Machine (`hull`)" bullets. Cover the items of design D2:
  - the directory `~/.local/state/hull/machines/<machine>/` with private `0700` directories, `lifecycle.lock` and `sessions/*.lock`, and the `flock` rules;
  - the join and leave steps;
  - the refusals for another running or starting machine and for a missing machine (`--hull-setup`);
  - standard input closed;
  - the lifecycle lock held only for transitions;
  - stale-lock cleanup and crash behavior.

  Verify that `python3 -I tools/render_docs.py` renders the section into `docs/macos.md`.
- [x] 1.2 Add the same section to `docs/templates/windows.md.tmpl`, after the "Dedicated Podman Machine (`hull`)" bullets, covering:
  - the folder `%LOCALAPPDATA%\hull\machines\<machine>\`;
  - `lifecycle.lock` opened with `FileShare.None`, held only for transitions (the wrappers wait 10 seconds for it);
  - `sessions\*.lock` created with `CreateNew`, `FileShare.None` and `DeleteOnClose`;
  - the join and leave steps with `podman.exe`, the refusals, and standard input closed.

  Verify that `docs/windows.md` holds the rendered section.
- [x] 1.3 In `docs/templates/toolchains.md.tmpl`, "Image recipes", add a paragraph on local images on macOS and Windows. It states that:
  - `add` looks the image up in the rootless engine of the dedicated machine, which is the "host engine" of the `add` error there;
  - an image built in another machine, such as `podman-machine-default`, must be built again in `hull`;
  - kits that build the image join the machine lease.

  It links the two lease sections. Verify that `docs/toolchains.md` holds the paragraph and that both links resolve to headings of the rendered guides.
- [x] 1.4 Run `python3 -I tools/render_docs.py --check` and `python3 -B tools/parallel_tests.py test_render_docs test_propagate`. Both pass, except `test_render_preview_against_sibling_wrappers`, which still fails on the README length of `hull-amber`, `hull-jade` and `hull-cobalt` as before this change. Record it as pre-existing.

## 2. Contract note

- [x] 2.1 In `docs/launcher-contract.md`, add to the Windows entry's machine bullet and to "macOS dedicated Podman Machine lifecycle" a note that the lease layout is a contract for host tools, which the guides document. A change to the layout breaks kits and needs a change to the `macos-launcher` or `windows-launcher` requirements. Verify with `git diff --check`.

## 3. Validation

- [x] 3.1 Commit the work on a branch. Run `python3 -I tools/select-tests.py main HEAD` and every check it prints. Record the output, its map SHA-256 and the results in a new top section of `docs/validation.md`.
- [x] 3.2 Run `python3 -B tools/parallel_tests.py test_macos_launcher` as the evidence for the macOS scenarios: a foreign process holding a lock in `sessions/`, stale-lock cleanup after `SIGKILL`, and the setup refusal. Record the result in the same section.
- [x] 3.3 Run `bash tools/powershell.sh .`, which includes `tests/windows/shim_tests.ps1` with the foreign-lock and CA-toggle cases, when the pinned PowerShell image is available in the session. Otherwise record it as unavailable, with the reason.
- [x] 3.4 Run `openspec validate document-machine-lease-contract --strict`, `python3 -I tools/legacy-names.py .` and `git diff --check main`. All pass.

## Follow-up after closure

- Windows PowerShell 5.1: `tools/windows-validate.ps1` on a Windows host, with the unchanged shim, as part of the next release's host follow-ups.
- The wrappers receive the rendered guides when they adopt the next reference tag.

## Workflow follow-up

- Archive the change after review, then commit and merge.
- Apply the `use-hull-machine-lease` changes in `al2023-systemd-toolchain` and `docgen-toolchain`, which link these guides.
