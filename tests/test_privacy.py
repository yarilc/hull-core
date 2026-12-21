"""Synthetic repositories for the standalone publication privacy checker."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECKER = Path(__file__).resolve().parents[1] / ".github/scripts/privacy.py"
SPEC = importlib.util.spec_from_file_location("privacy", CHECKER)
privacy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(privacy)

SAFE = "reviewer@users.noreply.github.com"
SAFE_WITH_ID = "42+review-bot[bot]@users.noreply.github.com"
PRIVATE = "sentinel-contact@private.test"
DOCUMENT_MAIL = "sentinel-contact@invalid-contact.demo"


class PrivacyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=os.environ.get("HULL_TEST_TMPDIR"))
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "source"
        # The runner's Git and GitHub event variables never reach the checker:
        # each case sets the ones it tests, so a run started by a tag behaves
        # like one started by a branch.
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(("GIT_", "GITHUB_", "HULL_PRIVACY_"))}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "main", str(self.repo), cwd=self.root)
        self.git("config", "user.name", "Sample Reviewer")
        self.git("config", "user.email", SAFE)
        self.initial = self.commit("pre-baseline", GIT_AUTHOR_EMAIL=PRIVATE, GIT_COMMITTER_EMAIL=PRIVATE)
        self.base = self.commit("baseline")
        self.checker = self.root / "privacy.py"
        self.checker.write_text(
            CHECKER.read_text().replace("BOUNDARIES = frozenset({",
                                        f"BOUNDARIES = frozenset({{\n    {self.base!r},"),
            encoding="utf-8",
        )

    def git(self, *args, cwd=None, **env):
        return self.git_result(*args, cwd=cwd, check=True, **env).stdout.strip()

    def git_result(self, *args, cwd=None, check=False, **env):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.repo, env=self.env | env,
            check=check, capture_output=True, text=True,
        )

    def commit(self, message, **env):
        self.git("commit", "--allow-empty", "-qm", message, **env)
        return self.git("rev-parse", "HEAD")

    def call(self, *args, cwd=None, **env):
        return subprocess.run(
            [sys.executable, "-I", "-B", str(self.checker), *args], cwd=cwd or self.repo,
            env=self.env | env, capture_output=True, text=True,
        )

    def result(self, proc, code, diagnostics=(), rejected=(PRIVATE,)):
        for secret in rejected:
            self.assertNotIn(secret, proc.stdout)
            self.assertNotIn(secret, proc.stderr)
        self.assertEqual(proc.returncode, code, proc.stderr)
        for diagnostic in diagnostics:
            self.assertIn(diagnostic, proc.stderr)

    def stage(self, name, content):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        self.git("add", "--", name)
        return path

    def allow_baseline(self, oid):
        self.checker.write_text(
            CHECKER.read_text().replace("BOUNDARIES = frozenset({",
                                        f"BOUNDARIES = frozenset({{\n    {oid!r},"),
            encoding="utf-8",
        )

    def test_identity_accepts_legacy_numeric_and_bot_addresses(self):
        self.result(self.call("identity", GIT_COMMITTER_EMAIL=SAFE_WITH_ID), 0)

    def test_webflow_is_only_a_committer(self):
        self.result(self.call("identity", GIT_COMMITTER_EMAIL="noreply@github.com"), 0)
        self.result(self.call("identity", GIT_AUTHOR_EMAIL="noreply@github.com"),
                    1, ("Disallowed author",))
        self.commit("web merge", GIT_COMMITTER_EMAIL="noreply@github.com")
        self.result(self.call("check", "--ref", "HEAD"), 0)

    def test_explicit_overrides_and_lookalikes_are_redacted(self):
        invalid = (
            PRIVATE, "reviewer@users.noreply.github.com.example",
            "reviewer@users-noreply.github.com", "x+reviewer@users.noreply.github.com",
            "review er@users.noreply.github.com", "-reviewer@users.noreply.github.com",
        )
        for address in invalid:
            with self.subTest(address=address):
                proc = self.call("identity", GIT_AUTHOR_EMAIL=address, GIT_COMMITTER_EMAIL=PRIVATE)
                self.result(proc, 1, ("Disallowed author", "Disallowed committer"), (PRIVATE, address))

    def test_raw_author_and_committer_are_checked_separately(self):
        author = self.commit("private author", GIT_AUTHOR_EMAIL=PRIVATE)
        committer = self.commit("private committer", GIT_COMMITTER_EMAIL=PRIVATE)
        self.result(self.call("check", "--ref", "refs/heads/main"), 1,
                    (f"Disallowed author identity in object {author[:12]}",
                     f"Disallowed committer identity in object {committer[:12]}"))

    def test_merge_and_mailmap_do_not_hide_side_commit(self):
        self.git("checkout", "-qb", "side")
        side = self.commit("private side author", GIT_AUTHOR_EMAIL=PRIVATE)
        self.git("checkout", "-q", "main")
        (self.repo / ".mailmap").write_text(f"Reviewer <{SAFE}> <{PRIVATE}>\n")
        self.git("add", ".mailmap")
        self.commit("mailmap")
        self.git("merge", "-q", "--no-edit", "side")
        self.result(self.call("check", "--ref", "HEAD"), 1, (side[:12],))

    def test_nested_tags_check_the_tagger_over_a_checked_commit(self):
        self.result(self.call("check", "--ref", "HEAD"), 0)
        self.git("tag", "-am", "inner", "inner", GIT_COMMITTER_EMAIL=PRIVATE)
        self.git("tag", "-am", "outer", "outer", "inner")
        inner = self.git("rev-parse", "refs/tags/inner")
        self.result(self.call("check", "--ref", "refs/tags/outer"), 1,
                    (f"Disallowed tagger identity in object {inner[:12]}",))

    def test_ambiguous_ref_and_noncommit_target_are_rejected(self):
        self.git("branch", "collision")
        self.git("tag", "collision")
        self.result(self.call("check", "--ref", "collision"), 2, ("unambiguous Git ref",))
        tree = self.git("rev-parse", "HEAD^{tree}")
        self.git("tag", "-am", "tree", "tree", tree)
        self.result(self.call("check", "--ref", "refs/tags/tree"), 2, ("pointing to a commit",))

    def test_errors_do_not_echo_ref_or_arguments(self):
        self.result(self.call("check", "--ref", PRIVATE), 2)
        self.result(self.call(PRIVATE), 2)

    def test_baseline_history_is_exempt_and_refs_are_unchanged(self):
        self.git("remote", "add", "origin", "ext::false")
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        before = self.git("show-ref", "--head")
        self.result(self.call("check", "--ref", "HEAD"), 0)
        self.assertEqual(self.git("show-ref", "--head"), before)
        new = self.commit("new author", GIT_AUTHOR_EMAIL=PRIVATE)
        before = self.git("show-ref", "--head")
        self.result(self.call("check", "--ref", "HEAD"), 1, (new[:12],))
        self.assertEqual(self.git("show-ref", "--head"), before)

    def test_missing_boundary_is_not_inferred_from_origin_main(self):
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        self.checker.write_text(CHECKER.read_text(), encoding="utf-8")
        self.result(self.call("check", "--ref", "HEAD"), 2, ("exactly one public baseline",))

    def test_multiple_ancestors_are_ambiguous(self):
        self.checker.write_text(
            self.checker.read_text().replace("BOUNDARIES = frozenset({",
                                             f"BOUNDARIES = frozenset({{\n    {self.initial!r},"),
            encoding="utf-8",
        )
        self.result(self.call("check", "--ref", "HEAD"), 2, ("exactly one public baseline",))

    def test_shallow_history_fails_even_if_boundary_is_present(self):
        clone = self.root / "shallow"
        self.git("clone", "-q", "--depth=1", self.repo.as_uri(), str(clone), cwd=self.root)
        self.result(self.call("check", "--ref", "HEAD", cwd=clone), 2, ("complete clone",))

    def test_missing_ancestor_does_not_fetch_promised_objects(self):
        missing = self.repo / ".git/objects" / self.initial[:2] / self.initial[2:]
        missing.unlink()
        marker = self.root / "remote-contact"
        self.git("remote", "add", "origin", f"ext::touch {marker}")
        self.git("config", "core.repositoryFormatVersion", "1")
        self.git("config", "extensions.partialClone", "origin")
        self.git("config", "remote.origin.promisor", "true")
        self.git("config", "protocol.ext.allow", "always")
        self.result(self.call("check", "--ref", "HEAD"), 2, ("complete clone",))
        self.assertFalse(marker.exists())

    def test_staged_scans_blob_instead_of_worktree(self):
        path = self.stage("README.md", f"```text\nEmail: {DOCUMENT_MAIL}\n```\n")
        path.write_text("Email: review@example.com\n")
        self.result(self.call("staged"), 1, ("personal mailbox at README.md:2",), (DOCUMENT_MAIL,))
        self.git("add", "README.md")
        path.write_text(DOCUMENT_MAIL)
        self.result(self.call("staged"), 0)

    def test_candidate_checks_tracked_docs_even_in_baseline(self):
        self.stage("openspec/changes/archive/old/spec.md", DOCUMENT_MAIL + "\n")
        self.allow_baseline(self.commit("old archive"))
        self.result(self.call("check", "--ref", "HEAD"), 1,
                    ("personal mailbox at openspec/changes/archive/old/spec.md:1",), (DOCUMENT_MAIL,))

    def test_templates_smoke_records_and_encoded_links_are_checked(self):
        profile = "/Users/sentinel-profile"
        self.stage("docs/templates/help/main.txt.tmpl", f"Saved in {profile}/project\n")
        self.stage("release-smoke.json", '{"path": "C:\\\\Users\\\\sentinel-profile\\\\trace"}\n')
        self.stage("help/main.txt", "[run](file:///%55sers%2Fsentinel-profile%2Ftrace)\n")
        proc = self.call("staged")
        self.result(proc, 1, ("docs/templates/help/main.txt.tmpl:1", "release-smoke.json:1",
                              "help/main.txt:1"), ("sentinel-profile",))

    def test_intermediate_side_branch_disclosure_survives_removal_in_tip(self):
        self.git("checkout", "-qb", "side")
        self.stage("README.md", DOCUMENT_MAIL + "\n")
        disclosure = self.commit("unsafe")
        self.git("rm", "README.md")
        self.commit("remove unsafe line")
        self.git("checkout", "-q", "main")
        self.commit("parallel main work")
        self.git("merge", "-q", "--no-edit", "side")
        self.result(self.call("check", "--ref", "HEAD"), 1, (disclosure[:12],), (DOCUMENT_MAIL,))

    def test_cleaning_a_rename_does_not_count_inherited_lines_as_additions(self):
        self.stage("old.md", DOCUMENT_MAIL + "\n" + "Retained background.\n" * 10)
        self.allow_baseline(self.commit("old document"))
        self.git("mv", "old.md", "new.md")
        path = self.repo / "new.md"
        path.write_text(path.read_text() + "Additional public details.\n")
        self.git("add", "new.md")
        self.commit("rename and update")
        self.stage("new.md", "Retained background.\n")
        self.commit("clean old finding")
        self.result(self.call("check", "--ref", "HEAD"), 0)

    def test_rename_with_new_disclosure_is_rejected_after_removal(self):
        self.stage("old.md", "Retained background.\n" * 10)
        self.commit("safe document")
        self.git("mv", "old.md", "new.md")
        self.stage("new.md", "Retained background.\n" * 10 + DOCUMENT_MAIL + "\n")
        renamed = self.commit("rename with unsafe addition")
        self.stage("new.md", "Retained background.\n")
        self.commit("clean")
        self.result(self.call("check", "--ref", "HEAD"), 1, ("new.md:11", renamed[:12]), (DOCUMENT_MAIL,))

    def test_profile_and_volume_syntax(self):
        for value in ("/home/sentinel-profile/app", "/var/home/sentinel-profile/app",
                      "/Users/sentinel-profile/app", r"d:\USERS\sentinel-profile\app",
                      "/mnt/C/uSeRs/sentinel-profile/app", "/Volumes/sentinel-volume/code/project",
                      "/Volumes/sentinel-volume"):
            with self.subTest(value=value):
                self.stage("help/main.txt", value + "\n")
                self.result(self.call("staged"), 1, ("path at help/main.txt:1",), (value,))

    def test_examples_and_attribution_are_allowed_without_suppressing_neighbors(self):
        examples = (
            "Copyright 2026 Sample Project",
            "https://github.com/example/demo and public alias @sample-project",
            "sudo systemctl status user@1000.service",
            "git clone git@github.com:example/demo",
            "ssh://git@github.com/example/demo",
            'Example URL: "https://token@github.com/"',
            "npm install @example/tool@1.2.3-beta.preview and tool@1.2.3",
            "dev@example.org and dev@my.example",
            "Rejected shapes: `user@github.com` and https://user@registry.npmjs.org/",
            r"/mnt/c/Users/operator/project and C:\Users\me\Desktop",
            "/home/user/test and /Users/example",
            "/homebrew/project and /Volumes/<workspace>/project and /Volumes/... and /Users/...",
        )
        self.stage("README.md", "\n".join(examples) + "\n")
        self.result(self.call("staged"), 0)
        self.stage("README.md", f"{examples[3]} {DOCUMENT_MAIL}\n")
        self.result(self.call("staged"), 1, ("README.md:1",), (DOCUMENT_MAIL,))
        self.stage("README.md", "Address: git@github.com\n")
        self.result(self.call("staged"), 1, ("README.md:1",), ("git@github.com",))
        # Only the bare placeholder local part is synthetic.
        for value in ("users@github.com", "user.name@github.com", "superuser@github.com"):
            with self.subTest(value=value):
                self.stage("README.md", f"Address: {value}\n")
                self.result(self.call("staged"), 1, ("README.md:1",), (value,))

    def test_invalid_utf8_and_sensitive_path_are_redacted(self):
        filename = f"docs/{DOCUMENT_MAIL}.md"
        path = self.stage(filename, "notes\n")
        self.result(self.call("staged"), 1, ("personal mailbox at file ",), (DOCUMENT_MAIL, filename))
        path.write_bytes(b"\xffread error")
        self.git("add", "--", filename)
        self.result(self.call("staged"), 2, ("Cannot read documentation at file ",),
                    (DOCUMENT_MAIL, filename, "read error"))

    def test_document_symlink_is_read_without_following_it(self):
        external = self.root / "external"
        external.write_text(DOCUMENT_MAIL)
        (self.repo / "guide.md").symlink_to("../external")
        self.git("add", "guide.md")
        self.result(self.call("staged"), 0)

    def test_hook_refuses_actual_commit_with_private_staged_blob_or_identity(self):
        self.result(self.call("hooks", "install"), 0)
        path = self.stage("README.md", DOCUMENT_MAIL + "\n")
        path.write_text("Sanitized\n")
        proc = self.git_result("commit", "-qm", "staged disclosure")
        self.result(proc, 1, ("README.md:1",), (DOCUMENT_MAIL,))
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.git("add", "README.md")
        proc = self.git_result("commit", "-qm", "author override", GIT_AUTHOR_EMAIL=PRIVATE)
        self.result(proc, 1, ("Disallowed author",))
        self.commit("approved")

    def test_hook_refuses_automatic_merge_with_unsafe_staged_result(self):
        self.git("checkout", "-qb", "side")
        self.stage("README.md", DOCUMENT_MAIL + "\n")
        self.commit("old side")
        self.git("checkout", "-q", "main")
        main = self.commit("main change")
        self.result(self.call("hooks", "install"), 0)
        proc = self.git_result("merge", "--no-edit", "side")
        self.result(proc, 1, ("README.md:1",), (DOCUMENT_MAIL,))
        self.assertEqual(self.git("rev-parse", "HEAD"), main)

    def test_hook_rejects_all_push_updates_including_safe_refs(self):
        bare = self.root / "destination.git"
        self.git("init", "--bare", "-q", str(bare), cwd=self.root)
        self.result(self.call("hooks", "install"), 0)
        self.git("push", "-q", str(bare), "HEAD:refs/heads/to-delete")
        self.git("tag", "-am", "unsafe", "unsafe", GIT_COMMITTER_EMAIL=PRIVATE)
        before = self.git("show-ref", cwd=bare)
        proc = self.git_result("push", "-q", str(bare), "HEAD:refs/heads/new",
                               ":refs/heads/to-delete", "refs/tags/unsafe")
        self.result(proc, 1, ("Disallowed tagger",))
        self.assertEqual(self.git("show-ref", cwd=bare), before)
        self.git("push", "-q", str(bare), ":refs/heads/to-delete")
        self.assertEqual(self.git_result("show-ref", cwd=bare).returncode, 1)

    def test_hook_conflicts_are_preflighted(self):
        hooks = self.repo / ".git/hooks"
        (hooks / "pre-push").write_bytes(b"#!/bin/sh\nexit 0\n")
        config = (self.repo / ".git/config").read_bytes()
        before = {path.name: path.read_bytes() for path in hooks.iterdir()}
        self.result(self.call("hooks", "install"), 1, ("Conflicting Git hook files",))
        self.assertEqual({path.name: path.read_bytes() for path in hooks.iterdir()}, before)
        self.assertEqual((self.repo / ".git/config").read_bytes(), config)
        (hooks / "pre-push").unlink()
        (hooks / "pre-push").symlink_to("pre-push.sample")
        self.result(self.call("hooks", "install"), 2, ("Conflicting Git hook files",))
        self.assertTrue((hooks / "pre-push").is_symlink())
        self.assertFalse((hooks / "pre-commit").exists())
        self.git("config", "core.hooksPath", "custom")
        self.result(self.call("hooks", "install"), 2, ("Custom Git hook path",))
        self.assertEqual(self.git("config", "--get", "core.hooksPath"), "custom")

    def test_hook_update_and_removal_preserve_operator_edits(self):
        self.result(self.call("hooks", "status"), 1, ("missing",))
        self.result(self.call("hooks", "install"), 0)
        hooks = self.repo / ".git/hooks"
        managed = hooks / privacy.HOOK_SCRIPT
        before = managed.stat().st_mtime_ns
        self.result(self.call("hooks", "install"), 0)
        self.assertEqual(managed.stat().st_mtime_ns, before)
        self.checker.write_bytes(self.checker.read_bytes() + b"\n# Reviewed update\n")
        self.result(self.call("hooks", "status"), 1, ("stale",))
        self.result(self.call("hooks", "install"), 0)
        self.result(self.call("hooks", "status"), 0)
        edited = hooks / "pre-push"
        edited.write_bytes(b"#!/bin/sh\nexit 0\n")
        self.result(self.call("hooks", "remove"), 1, ("preserved",))
        self.assertEqual(edited.read_bytes(), b"#!/bin/sh\nexit 0\n")
        self.assertFalse(managed.exists())
        self.assertFalse((hooks / "pre-commit").exists())

    def test_documented_hook_commands_share_installation_with_linked_worktree(self):
        clone = self.root / "clone"
        worktree = self.root / "linked"
        self.git("clone", "-q", str(self.repo), str(clone), cwd=self.root)
        self.git("config", "--local", "user.name", "Sample Reviewer", cwd=clone)
        self.git("config", "--local", "user.email", SAFE, cwd=clone)
        self.git("tag", "-am", "release", "v1.2.3", cwd=clone)
        self.git("worktree", "add", "-qb", "linked", str(worktree), cwd=clone)
        config = (clone / ".git/config").read_bytes()
        self.result(self.call("identity", cwd=clone), 0)
        self.result(self.call("hooks", "install", cwd=clone), 0)
        self.result(self.call("hooks", "status", cwd=worktree), 0)
        self.result(self.call("check", "--ref", "refs/heads/main", cwd=worktree), 0)
        self.result(self.call("check", "--ref", "refs/tags/v1.2.3", cwd=worktree), 0)
        proc = self.git_result("commit", "--allow-empty", "-qm", "linked", cwd=worktree,
                               GIT_COMMITTER_EMAIL=PRIVATE)
        self.result(proc, 1, ("Disallowed committer",))
        self.result(self.call("hooks", "remove", cwd=worktree), 0)
        self.result(self.call("hooks", "status", cwd=clone), 1, ("missing",))
        self.assertEqual((clone / ".git/config").read_bytes(), config)

    def test_ci_pull_request_checks_history_and_the_tested_tree(self):
        flagged = self.commit("unsafe proposed ancestor", GIT_AUTHOR_EMAIL=PRIVATE)
        proposed = self.commit("safe proposed commit")
        # This last commit stands in for the tested merge outside the PR head.
        self.stage("help/main.txt", DOCUMENT_MAIL + "\n")
        self.commit("tested tree")
        self.result(self.call("ci", GITHUB_EVENT_NAME="pull_request", GITHUB_REF="refs/pull/42/merge",
                              HULL_PRIVACY_PR_HEAD=proposed),
                    1, (flagged[:12], "help/main.txt:1"), (PRIVATE, DOCUMENT_MAIL))
        self.result(self.call("ci", GITHUB_EVENT_NAME="pull_request", HULL_PRIVACY_PR_HEAD=PRIVATE),
                    2, ("invalid pull request head",))

    def test_ci_main_checks_tested_history(self):
        flagged = self.commit("private main commit", GIT_COMMITTER_EMAIL=PRIVATE)
        self.commit("safe main commit")
        self.result(self.call("ci", GITHUB_EVENT_NAME="push", GITHUB_REF="refs/heads/main"),
                    1, (flagged[:12],))

    def test_ci_release_checks_annotated_tag_and_tested_commit(self):
        self.git("tag", "-am", "release", "v1.2.3", GIT_COMMITTER_EMAIL=PRIVATE)
        env = dict(GITHUB_EVENT_NAME="push", GITHUB_REF="refs/tags/v1.2.3")
        self.result(self.call("ci", **env), 1, ("Disallowed tagger",))
        self.commit("a different commit")
        self.result(self.call("ci", **env), 2, ("Release tag does not point to the tested commit",))
        self.git("tag", "-am", "release", "v1.2.4")
        self.result(self.call("ci", **(env | {"GITHUB_REF": "refs/tags/v1.2.4"})), 0)


class ReferencePolicyTests(unittest.TestCase):
    def test_product_and_kit_ship_identical_checkers(self):
        root = CHECKER.parents[2]
        kit = root / "toolchain-kit" / CHECKER.relative_to(root)
        self.assertEqual(CHECKER.read_bytes(), kit.read_bytes())
        self.assertEqual(privacy.REPOSITORY_RECORDS, {
            "docs/validation.md", "AGENTS.md", "CLAUDE.md", "release-smoke.json",
        })

    def test_ci_privacy_precedes_other_checks_and_release_requires_verify(self):
        for root in (CHECKER.parents[2], CHECKER.parents[2] / "toolchain-kit"):
            with self.subTest(template=root.name):
                workflows = root / ".github/workflows"
                ci = (workflows / "ci.yml").read_text()
                before, after = ci.split("      - name: Check Git and documentation privacy\n")
                self.assertIn("fetch-depth: 0", before)
                self.assertIn("setup-python@", before)
                self.assertIn("permissions:\n  contents: read", before)
                self.assertIn("github.event.pull_request.head.sha", after)
                self.assertNotIn("Static checks", before)
                release = (workflows / "release.yml").read_text()
                self.assertIn("uses: ./.github/workflows/ci.yml", release)
                self.assertIn("  release:\n    needs: verify", release)
