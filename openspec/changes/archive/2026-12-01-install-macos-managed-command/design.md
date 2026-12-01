# Design

## Context

See proposal.md for the motivation. Today on macOS:

```
Mac                                                  Podman Machine guest
checkout/<wrapper>.sh (Darwin branch)
  -> python3 -IB launcher/macos/entry.py   --ssh-->  guest.py prepare/run
     imports setup/common.py from the checkout         setup: staged checkout files,
     setup: sends every MANIFEST file                  questionnaire, consent, activation
     launch: sends args and protected paths            launch: installed release's guest.py,
                                                       then setup/launch.py with the guest's
                                                       managed command
```

- The entry runs from wherever it was invoked. `launcher_paths()` resolves it and records the symlinks it crosses. Its directory, those symlinks' parents, the machine's control files and the Mac state directory form the protected set.
- Setup questions, consent and activation all happen in the guest.
- The entry learns only the guest setup's exit status.

On Linux, setup writes `~/.local/bin/<name>` as a dispatcher into the installed release, checked by `owned_command()`, and `path_guidance()` prints the `PATH` line for `~/.bashrc`. The Windows entry copies every setup input into a per-user folder and adds it to the user `PATH` (`--container-install`).

## Goals / Non-Goals

**Goals:**

- A Mac command that keeps working when the checkout moves, changes or is removed. It runs a copy installed by the setup that last completed.
- One consent, in the existing setup plan, and no change on the Mac unless the guest setup completes.
- The same protection as for the checkout entry.

**Non-Goals:**

- An uninstall operation. Removal stays manual and documented.
- Pruning older Mac copies, which Linux does not do either.
- Changing the guest's managed command, its questionnaire question or the guest launch request format.
- Editing `~/.zshrc` or other shell startup files.

## Decisions

1. **The Mac layout mirrors Linux.**
   - The installation is `~/.local/lib/<name>`, with `releases/<uuid>` and a `current` symlink. The command is `~/.local/bin/<name>`. Both paths are fixed and named after the profile.
   - The directories are created with mode `0700`. Their ancestors must be owned by the caller or root and must not be group- or other-writable, as `checked_host_path` already requires.
   - *Alternative:* a dispatcher to the checkout would break when the checkout moves. It would also run Mac code that no completed setup has paired with the guest release.
2. **Copy every setup input.**
   - The copy holds the same `MANIFEST` files that setup sends to the guest. The installed command can therefore rerun `--container-setup` by itself, as the Windows copy does.
   - Files take the release modes used by `setup.copy_inputs`. Carriage returns are refused as in setup.
   - The entry reads each file once and writes those exact bytes. The copy and the guest request therefore match even if the checkout changes during setup.
3. **Consent through the setup plan.**
   - For a setup request only, the entry adds `WRAPPER_MACOS_COMMAND=<command path>` to the request environment. The guest passes it to setup with the rest of that environment. The request keys stay as they are.
   - Setup then prints `macOS command: <path> (installed copy in ~/.local/lib/<name>/current, written on the Mac after activation)` in its plan. Its last step becomes `Start sessions with <path> from a shared project directory.`
   - Before the guest is contacted, the entry checks the command path. A symlink, a non-file, a foreign owner or content other than the managed dispatcher stops setup with the path named.
4. **Install after the guest exits 0.**
   - After a guest setup exit status of 0, the entry writes the copy into a new `releases/<uuid>`. It then replaces `current` through a temporary symlink and `os.replace`.
   - The command is written through a temporary file and `os.replace`, mode `0700`, only when its content differs.
   - When the entry itself runs from the current installed copy, it installs no new copy and only rewrites a missing command.
   - Any other exit status, including declined consent (1) or an interrupt (130), writes nothing on the Mac.
   - A failure after guest activation reports `the guest release is active, but the macOS command was not updated: <reason>; rerun --container-setup` and returns 1. The previous `current` and command stay in place.
5. **The dispatcher.** The managed command runs `/bin/bash` explicitly: the macOS `bash` 3.2 is enough, because the entry script's Darwin branch goes straight to Python. The installation path is quoted with `shlex.quote`.

   ```sh
   #!/bin/sh
   # Managed by <name> setup.
   exec /bin/bash '<home>/.local/lib/<name>/current/<wrapper>' "$@"
   ```

   Ownership is checked on the exact content, as on Linux.
6. **Protected paths.** The entry always adds three paths to its protected set: the Mac installation directory, its `current` link and the command. It sends them to the guest with the others, so launches from either entry refuse a workspace that overlaps them.
7. **`PATH` guidance on the Mac.** After installing, the entry prints `macOS command: <path>`. When the command's directory is not among the resolved entries of the Mac `PATH`, it then prints:

   ```
   The managed command directory is not on PATH. Use the absolute command or run:
     export PATH="$HOME/.local/bin:$PATH"
   For future terminals, add that export line to ~/.zshrc (the default macOS shell). Setup does not edit it.
   ```

## Risks / Trade-offs

- [The guest release and the Mac copy diverge when the Mac step fails] → The message says so, and the next completed setup installs both. Until then, the previous command runs the previous copy against the newer guest release. The request format is unchanged, so that pairing keeps working.
- [Concurrent setups from two terminals] → The guest's installation lock serializes them. On the Mac each writes its own `releases/<uuid>`, and the last atomic `current` replacement wins.
- [A home with spaces or Unicode] → Paths are quoted in the dispatcher. The tests use a home with a space.
- [Old copies accumulate] → They are small, as on Linux. Removal by hand is documented.

## Migration Plan

Rerun `--container-setup` from the checkout on the Mac. The command appears after the next completed setup, and the checkout entry keeps working. The change closes as `sandbox-ref-47`, and the sibling wrappers adopt it through `tools/propagate.py`.
