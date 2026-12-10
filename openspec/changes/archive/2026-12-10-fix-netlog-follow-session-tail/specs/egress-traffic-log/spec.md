## MODIFIED Requirements

### Requirement: Traffic log command

The host SHALL provide `--hull-netlog` as the first argument for the project of the current directory. It SHALL print the log of the running session (the most recent if several run), or else of the latest retained one. `--follow` SHALL stream new records until interrupted or the selected session ends. `--session <n>` SHALL select the n-th most recent retained log. Output SHALL be one readable line per record. `--json` SHALL print raw records.

#### Scenario: Follow a running session

- **WHEN** the operator runs `--hull-netlog --follow` on the host while a mirror session of the project runs
- **THEN** each new request appears as it is recorded, until the session ends or the operator interrupts

#### Scenario: The final records move to retention between polls

- **WHEN** a followed session appends its final records after the last poll and moves its log to retention during normal shutdown
- **THEN** the follower emits every remaining complete record for that session exactly once and in file order before reporting that the session ended
- **AND** this holds for both readable output and `--json`

#### Scenario: The selected session's log first becomes available in retention

- **WHEN** the selected running session creates and retains its log before the follower can open the live file, and that session's retained log is available
- **THEN** the follower emits that log's complete records once and finishes, even if a different session in the project has a newer retained log

#### Scenario: A followed session ends without records

- **WHEN** the selected running session ends without creating a traffic log
- **THEN** the follower reports that the session ended and exits successfully with empty record output

#### Scenario: No traffic log available

- **WHEN** the project has no running session and no retained log, or the only sessions ran offline or unrestricted
- **THEN** the command states that no traffic log exists and that `offline` and `unrestricted` sessions produce none
