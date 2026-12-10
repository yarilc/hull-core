# Design

## Context

The trusted proxy appends to `logs/traffic.jsonl` in the session directory. The launcher stops the proxy, runs retention within its shutdown budget and removes the session directory. In `setup/netlog.py`, the follower saves its byte offset and incomplete line but reopens the live path at each poll. The retainer currently removes the active marker before renaming the file. The final read can therefore race the rename or attempt to open a path that has already moved. The existing follow test gives the reader time to see the last line before retention. See the [proposal](proposal.md) and [specification delta](specs/egress-traffic-log/spec.md).

## Goals / Non-Goals

**Goals**

- Tie the follower to the session selected at the start of the command.
- Preserve the read position and partial-line buffer through shutdown.
- Keep snapshot reads, on-disk retention and shutdown diagnostics compatible.

**Non-Goals**

- Traffic record content, the proxy lifecycle and the reference rollout are handled by their existing workflows.

## Decisions

### Keep the opened log through the rename

Open the live file through the existing regular-file check and keep its descriptor for the lifetime of the follow. The retained path names the same file after the rename, so reading through the descriptor preserves both the position and any buffered partial line. After the session ends, drain complete lines from this same descriptor before reporting completion. Close the descriptor on every exit path, including Ctrl-C.

### Coordinate retention with the follower's first open

Keep the active marker present until the retention attempt has finished. On successful retention the final file is visible before clearing the marker. Clear the marker on an empty session or a retention failure as well, so followers terminate and launcher diagnostics keep their current behavior. A follower that has not opened a file at shutdown can check the retained directory for the original session's exact token. Use the existing per-project directory and validated file-opening rules for that fallback.

Read only newline-terminated records and preserve the existing readable and JSON output paths. The selected session determines the fallback even when another session finishes in the same project. One-shot reads and `--session <n>` keep the existing selection order.

## Risks / Trade-offs

- The open descriptor may briefly outlive pruning of a retained path. Close it as soon as the follow ends. If a follower has yet to open its log, the fallback covers files still present within the existing retention window.
- A retention timeout can leave the marker until the launcher removes the session directory. Keep the existing session-directory termination check and limit the final lookup to the selected session.

## Migration Plan

Land the shared helper and deterministic regressions in Hull core. The existing active-marker and retained-file formats remain readable across an upgrade or rollback. The next reference adoption carries the helper and tests to the six wrappers.
