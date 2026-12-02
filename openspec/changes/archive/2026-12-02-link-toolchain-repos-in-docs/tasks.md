# Tasks

## 1. Link Standalone Toolchain Repositories

- [x] 1.1 Update the "Standalone Toolchain Repositories" table in `docs/templates/toolchains.md.tmpl` so all nine repository names link to `https://github.com/yarilc/<repo>`, and regenerate `docs/toolchains.md` with `python3 -I tools/render_docs.py`; verify `python3 -I tools/render_docs.py --check` passes.
- [x] 1.2 Record the concise `sandbox-ref-51` entry in `docs/validation.md` and update the `Sandbox (reference)` row in `docs/network-contract.md`; verify `git diff --check` and `openspec validate link-toolchain-repos-in-docs --strict` pass.

## Workflow follow-up

- Review `docs/toolchains.md`, then run `/openspec-archive-change`, commit, merge to `main`, and create annotated tag `sandbox-ref-51` so `tools/propagate.py` delivers the linked `docs/toolchains.md` to all five sibling wrappers.
