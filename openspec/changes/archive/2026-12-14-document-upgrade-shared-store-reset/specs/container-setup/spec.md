# Spec Delta

## ADDED Requirements

### Requirement: Upgrade documentation covers shared-store reset
The setup guide (`docs/setup.md`), the toolchain guide (`docs/toolchains.md`), and the dependency mirror and ACL guide (`docs/mirrors.md`) SHALL state that shared host stores (toolchains, dependency mirror profiles, and project egress ACLs) are not guaranteed backward-compatible across Hull upgrades, and SHALL instruct operators to remove them before upgrading and reload them afterward.

#### Scenario: Setup guide documents upgrade reset procedure
- **WHEN** an operator reads the managed installation upgrade guidance in `docs/setup.md`
- **THEN** it states that backward compatibility for shared stores across Hull upgrades is not guaranteed
- **AND** it instructs the operator to remove toolchains, mirror profiles, and project ACLs before upgrading and reload them afterward, naming the `--hull-toolchain`, `--hull-mirror`, and `--hull-acl` commands

#### Scenario: Toolchain guide documents upgrade reset procedure
- **WHEN** an operator reads the rendered `docs/toolchains.md` of any Hull wrapper
- **THEN** it instructs the operator to remove installed toolchains (`--hull-toolchain remove <name>`) before a Hull version upgrade and add them again (`--hull-toolchain add <recipe.json>`) afterward

#### Scenario: Mirror and ACL guide documents upgrade reset procedure
- **WHEN** an operator reads the rendered `docs/mirrors.md` of any Hull wrapper
- **THEN** it instructs the operator to remove mirror profiles (`--hull-mirror remove <name>`) and project ACLs (`--hull-acl remove <id>`) before a Hull version upgrade and reload them with `add` afterward
