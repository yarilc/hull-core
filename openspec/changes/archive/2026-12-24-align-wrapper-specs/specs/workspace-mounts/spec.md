## MODIFIED Requirements

### Requirement: Document parent-directory usage and access scope
Wrapper help SHALL list `--hull-git-worktree` and explain the parent mount. `README.md` SHALL show concise worktree invocation, and the linked `docs/security.md` guide SHALL show usage from a worktree root, shell-mode composition, the mounted and initial paths, direct parent selection, writable sibling access, and the limitation for Git references outside that parent.

#### Scenario: Read documented worktree usage
- **WHEN** a user reads the worktree instructions in `README.md` and `docs/security.md`
- **THEN** an example changes directory to `/path/to/root/main` and invokes the wrapper using its managed command or absolute path
- **AND** the text explains that `/path/to/root` is mounted read/write while the session starts in `/path/to/root/main`
- **AND** it explains that sibling contents become writable, no Git root detection occurs, and references outside the parent are not exposed by this option
- **AND** an example shows shell-mode composition where applicable (`--hull-shell` on an agent wrapper, `-c` on a shell wrapper)

#### Scenario: Discover the option in wrapper help
- **WHEN** the caller runs `--hull-help`
- **THEN** help lists `--hull-git-worktree` and describes mounting the parent of the current directory

### Requirement: Worktree option composition
The wrapper SHALL consume `--hull-git-worktree` as a boolean option without forwarding it to the session application. It SHALL support this option with `--hull-shell` and `--hull-build` and preserve other session arguments under the existing forwarding rules.

#### Scenario: Session arguments are forwarded
- **WHEN** the caller launches with `--hull-git-worktree -c "git status"`
- **THEN** the session receives `-c` and `git status` as separate arguments
- **AND** the session does not receive `--hull-git-worktree`

#### Scenario: Shell mode uses the parent mount
- **WHEN** the caller launches from `/path/to/root/main` with `--hull-shell --hull-git-worktree`
- **THEN** the shell starts in `/path/to/root/main` with `/path/to/root` mounted read/write at its host path

#### Scenario: Explicit image build and parent mount
- **WHEN** the caller launches with `--hull-build --hull-git-worktree`
- **THEN** the wrapper builds the image before starting the container with the parent-directory workspace mount
