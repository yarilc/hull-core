# Tasks

## 1. Help templates and renderer

- [x] 1.1 Extend `tools/render_docs.py` to render `docs/templates/help/<topic>.txt.tmpl` (topics `main`, `toolchain`, `mirror`, `acl`, `netlog`) into `<target>/help/<topic>.txt` without a generated-file notice. Add tokens for the network and provider sections (profile and `agent/policies/default.json`) and for the agent part read from `agent/help.txt` (LF and ASCII enforced like `readme-notes.md`). Make `--check` cover the help files. Verify with new cases in `tests/test_render_docs.py`: rendering, a stale file named by `--check`, and CR or non-ASCII rejection in `agent/help.txt`.
- [x] 1.2 Write `docs/templates/help/main.txt.tmpl` from the current `usage()` heredoc plus the two trailing mirror and ACL sentences, with the option list regrouped as in design D4 and every other line unchanged. Verify that rendering for `hull-core` reproduces today's environment, setup and security text line for line (diff against the output of `bash ./hull-core.sh --hull-help` before the change).
- [x] 1.3 Write the `toolchain`, `mirror`, `acl` and `netlog` templates with the shape of design D5, taking content from `docs/toolchains.md` and `docs/mirrors.md`. Verify with `tests/test_render_docs.py` that each rendered topic names every subcommand or option of its module and its guide.
- [x] 1.4 Add an empty `agent/help.txt` and the rendered `help/*.txt` to `hull-core`, and add `agent/help.txt` to the fixture profiles in `tests/fixtures/agent/` (one synthetic variable) and `tests/fixtures/shell-agent/` (empty). Verify that `python3 -I tools/render_docs.py --check` passes.

## 2. Linux launcher core and management commands

- [x] 2.1 Make `usage()` in `launcher/core.sh` print `help/main.txt` with builtins only. Remove the heredoc, the run-time substitution and the `agent_help` call, and stop with `help file missing: <path>; reinstall or run setup` (status 1) when the file is absent. Verify with `tests/test_launcher.py`: help without readlink, Podman, timeout or Python, with `<P>_PODMAN=1`, and with the help file removed.
- [x] 2.2 Dispatch `--hull-toolchain|--hull-mirror|--hull-acl|--hull-netlog` followed by exactly `help` or `--help` to `help/<topic>.txt` before the `python3` check, and leave every other form to the modules. Verify with `tests/test_launcher.py` cases for each command and both forms, without Python on `PATH`, and for `--hull-acl help list` reaching the module.
- [x] 2.3 Append `| help` to the usage lines of `setup/toolchains.py`, `setup/mirrors.py`, `setup/acl.py` and `setup/netlog.py`, and to the `launch-env` guard message in `core.sh`. Verify with the module unit tests that unknown subcommands print the updated usage.
- [x] 2.4 Add `help/main.txt`, the four topic files and `agent/help.txt` to `MANIFEST` in `setup/common.py`. Verify with the setup tests that an installed release contains them and that `--hull-help` from the managed launcher prints the installed release's file.
- [x] 2.5 Switch the shared tests that assert help text to the fixture profiles' rendered help, rendered through `tools/render_docs.py` by the test helper instead of hard-coded strings. Verify that `python3 -B tools/parallel_tests.py test_launcher test_setup_wrapper` passes.
- [x] 2.6 Remove `agent_help` from `docs/launcher-contract.md` and document `agent/help.txt` and the `help/` files there. Update `docs/launcher-test-map.md` if it maps help cases. Verify that the contract's hook table matches the hooks `core.sh` calls.

## 3. macOS entry

- [x] 3.1 In `launcher/macos/entry.py`, print the macOS part (including `<P>_MACOS_MACHINE` and `<P>_MACOS_INSTALL_DIR`) followed by `ROOT/help/main.txt` for `--hull-help`. Print `ROOT/help/<topic>.txt` for exactly `--hull-<cmd> help|--help`, before the platform check and any machine call, and handle a missing file as in design D3. Verify with `tests/test_macos_launcher.py` that both help kinds work on a non-Darwin host with no Podman stub, from the checkout and from an installed Mac copy, and that no machine command is recorded.
- [x] 3.2 Remove the bare `--help` shortcut from `main()` in `launcher/macos/entry.py`, so `--hull-help` is the only help option of the entry. Verify with `tests/test_macos_launcher.py` that `['--help']` and `['-c', 'x', '--help']` reach the guest request unchanged, that `['--help', '--hull-setup']` is rejected as a setup option combined with another argument, and that `['--help', '--hull-help']` still prints the wrapper help.

## 4. Windows entry

- [x] 4.1 In `launcher/windows/core.ps1`, print `Write-WindowsHelp` followed by `help\main.txt` of the checkout or installed copy, and remove the `wsl.exe` and machine queries from the help branch. Add the exact two-argument topic match before any Podman or WSL call. Keep the files ASCII and compatible with PowerShell 5.1. Verify with `tests/windows/shim_tests.ps1` (help with the machine running, stopped, missing, and with `podman.exe` absent; topic help with the machine stopped; `--hull-mirror help npm` passing through) through `bash tools/powershell.sh .`.
- [x] 4.2 Update `docs/windows.md` (template and rendered) where it describes help behavior with a stopped machine. Verify with `python3 -I tools/render_docs.py --check`.

## 5. Alignment, propagation and test map

- [x] 5.1 Classify `help/` and `agent/help.txt` as per-wrapper files in `tests/test_alignment.py`, and fail when an agent part defines `agent_help`, naming `agent/help.txt`. Verify with a fixture case for a leftover hook and with `python3 -B tools/parallel_tests.py test_alignment`.
- [x] 5.2 Make `tools/propagate.py` render `help/` for siblings alongside the docs, and add the adoption checklist step "move the `agent_help` text to `agent/help.txt` and remove the hook". Update `docs/propagation.md`. Verify with `tests/test_propagate.py` (dry run lists the help files, `--apply` writes them, and the checklist shows the step).
- [x] 5.3 Cover `docs/templates/help/`, `help/` and `agent/help.txt` in `tools/test-areas.json`. Verify that `python3 -B tools/parallel_tests.py test_areas` passes and that `python3 -I tools/select-tests.py` maps each new path.
- [x] 5.4 Update `AGENTS.md` (per-wrapper file list, help source), the README command table (mention `<cmd> help`) through its template, and `CHANGELOG.md`, including the breaking hook removal for wrapper authors. Verify with `python3 -I tools/render_docs.py --check` and `python3 -I tools/legacy-names.py`.

## 6. Integration checks

- [x] 6.1 Run what `python3 -I tools/select-tests.py` prints for the changed files, with independent checks in parallel subagents. Also run `bash -n` on changed shell scripts, `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .` and `git diff --check`. Record the selection with its `map sha256` and the results in `docs/validation.md`, and list checks the session cannot run as unavailable with their reason.
- [x] 6.2 Compare `bash ./hull-core.sh --hull-help` and `bash ./hull-core.sh --hull-toolchain help` with the macOS entry output under the test harness and with the shim output. Verify that the common part is byte-identical across the three entries, and that the macOS and Windows outputs do not change between machine running, stopped, missing and Podman absent (fakes record no Podman or WSL command).

## Follow-up after closure

- Run `tools/windows-validate.ps1` on Windows PowerShell 5.1 and check `--hull-help` and `--hull-toolchain help` with the dedicated machine stopped.
- On an Apple Silicon Mac, check `--hull-help` and `--hull-acl help` from the checkout and from the managed command with the `hull` machine stopped and with Podman absent.
- Adopt the tag in the five sibling wrappers with `tools/propagate.py`, moving each `agent_help` text to `agent/help.txt`, then run `tools/adoption-run.sh` on WSL or the native Linux host.
