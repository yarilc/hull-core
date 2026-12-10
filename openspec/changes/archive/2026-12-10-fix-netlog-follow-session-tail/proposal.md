# Proposal

## Why

During shutdown, the launcher moves the live traffic log to the retained logs. If that move happens between polls, `--hull-netlog --follow` can miss the final records and report that the session ended even though those records are in the retained log.

## What Changes

- Drain the last complete records of the selected session in order and exactly once before printing the session-ended message.
- Handle a session that creates its first log and moves it to retention before the follower can open the live file.
- Add deterministic regression tests for the handoff, partial lines and concurrent sessions in the same project.

## Capabilities

### New Capabilities

### Modified Capabilities

- `egress-traffic-log` specifies the completion of a live follow across the move to retention.

## Impact

The change is in Hull core's shared `setup/netlog.py` and its host-side tests. It uses the existing command, output formats, session identity and private retained log layout. The six wrappers receive the fix through the next shared reference adoption.
