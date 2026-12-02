# Spec Delta

## ADDED Requirements

### Requirement: Templated user documentation rendering
`sandbox-container` SHALL keep agent-neutral user documentation templates in `docs/templates/*.md.tmpl` and render `README.md` plus `docs/{linux,macos,windows,toolchains,mirrors,security}.md` from `<target>/agent/profile.json` and optional `agent/readme-notes.md`. Rendering SHALL fail on any unknown or unresolved placeholder. When `<new>` contains `docs/templates/`, `tools/propagate.py` SHALL plan and write rendered docs without copying raw templates.

#### Scenario: Reference docs match templates without drift
- **WHEN** `tools/render_docs.py --check` runs in `sandbox-container`
- **THEN** it verifies that `README.md` and the six guides in `docs/` match the rendered output of `docs/templates/` byte for byte and exits zero
- **AND** it exits nonzero naming any stale file when a template and its rendered file diverge

#### Scenario: Propagation renders target-specific docs from templates
- **WHEN** `tools/propagate.py` runs dry-run or `--apply` for a new tag containing `docs/templates/` against a wrapper checkout
- **THEN** dry-run lists the rendered documentation files without writing anything and `--apply` renders each template with the target's `agent/profile.json` and optional `agent/readme-notes.md`, writing exact wrapper names, variables, and allowed hosts without copying `docs/templates/` into the target
- **AND** raw templates contain no agent identifiers and rendered docs stay outside `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`

#### Scenario: Unresolved or unknown placeholder rejected
- **WHEN** a template contains an unknown or unexpanded `{{...}}` token
- **THEN** rendering fails before writing any file and reports the offending placeholder and template

#### Scenario: Legacy tags without templates keep prior behavior
- **WHEN** `tools/propagate.py` runs for a new tag that has no `docs/templates/` directory
- **THEN** it performs no template rendering and keeps its existing shared-file and document-rewriting behavior unchanged

## MODIFIED Requirements

### Requirement: Current-state references only
An applied run SHALL replace the old tag and commit with the new ones only in non-templated current-state documents (`AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md`, and the current references of `docs/network-contract.md`; plus `README.md` only when not rendered from `docs/templates/`). It SHALL NOT change `docs/validation.md`, `CHANGELOG.md`, `todo.md` or archived OpenSpec changes, which record history.

#### Scenario: Historical record keeps the old tag
- **WHEN** the target's validation record and changelog mention the old tag
- **THEN** those files are unchanged after the applied run, while the current-state documents and network contract name the new tag

#### Scenario: Templated docs rendered instead of regex-rewritten
- **WHEN** `<new>` contains `docs/templates/README.md.tmpl` and `tools/propagate.py --apply` runs on a target checkout
- **THEN** `README.md` is generated directly from the template with `<new>` and `<new_commit>` rather than regex-rewritten by the legacy document pass, while `docs/network-contract.md` and other non-templated current-state documents keep tag rewriting
